"""Tests for the binary feed parser.

Every expected value is pinned. Streams are built from lists of messages by encode() below, which uses Python's
struct module ('>' = big-endian, no padding), and the answers come from model(), which applies the same message
list to a dict of orders. Neither reads bytes back, so validation checks the C++ decoder against an independent
encoder and book.

A stream is a list of items:
    ("A", ts, id, side, qty, price)   ("E", ts, id, qty)   ("X", ts, id, qty)   ("D", ts, id)
    ("U", ts, old_id, new_id, qty, price)                   ("?", type_byte, payload)   unknown type
    ("bad", raw_frame_bytes)          a malformed frame (L == 0, or L below the type's size): parsing stops there
Known messages may carry extra=b"..." as a trailing dict: ("A", ..., {"extra": b"\\x00\\x01"}).
"""
import random
import struct

from engine.spec import fn

SIZE = {"A": 24, "E": 19, "X": 19, "D": 15, "U": 31}


def body(item):
    kind = item[0]
    extra = item[-1].get("extra", b"") if isinstance(item[-1], dict) else b""
    f = item[:-1] if isinstance(item[-1], dict) else item
    if kind == "?":
        return bytes([f[1]]) + f[2]
    ts = f[1].to_bytes(6, "big")
    if kind == "A":
        b = b"A" + ts + struct.pack(">QcIi", f[2], f[3].encode(), f[4], f[5])
    elif kind in "EX":
        b = kind.encode() + ts + struct.pack(">QI", f[2], f[3])
    elif kind == "D":
        b = b"D" + ts + struct.pack(">Q", f[2])
    elif kind == "U":
        b = b"U" + ts + struct.pack(">QQIi", f[2], f[3], f[4], f[5])
    assert len(b) == SIZE[kind]
    return b + extra


def frame(item):
    if item[0] == "bad":
        return item[1]
    b = body(item)
    return struct.pack(">H", len(b)) + b


def encode(items):
    """(the stream's bytes, the offset of each item's length prefix)"""
    frames, offsets, at = [], [], 0
    for it in items:
        offsets.append(at)
        frames.append(frame(it))
        at += len(frames[-1])
    return b"".join(frames), offsets


def model(items, cut=None):
    """What parse_feed returns for encode(items), cut to its first `cut` bytes if given."""
    data, offsets = encode(items)
    end = len(data) if cut is None else cut
    orders, events, error = {}, [], None
    for it, off in zip(items, offsets):
        if off >= end:
            break
        if off + len(frame(it)) > end or it[0] == "bad":
            error = off
            break
        f = it[:-1] if isinstance(it[-1], dict) else it
        kind = f[0]
        if kind == "A":
            _, ts, oid, side, qty, price = f
            orders[oid] = [side, price, qty]
            events.append([ts, "A", oid, price, qty])
        elif kind in "EX" and f[2] in orders:
            _, ts, oid, qty = f
            o = orders[oid]
            assert 1 <= qty <= o[2]
            o[2] -= qty
            events.append([ts, kind, oid, o[1], qty])
            if o[2] == 0:
                del orders[oid]
        elif kind == "D" and f[2] in orders:
            o = orders.pop(f[2])
            events.append([f[1], "D", f[2], o[1], o[2]])
        elif kind == "U" and f[2] in orders:
            _, ts, old, new, qty, price = f
            side = orders.pop(old)[0]
            assert new not in orders
            orders[new] = [side, price, qty]
            events.append([ts, "U", new, price, qty])
    best = {}
    for side, pick in (("B", max), ("S", min)):
        prices = [o[1] for o in orders.values() if o[0] == side]
        if prices:
            p = pick(prices)
            best[side] = [p, sum(o[2] for o in orders.values() if o[0] == side and o[1] == p)]
        else:
            best[side] = None
    return {"events": events, "best_bid": best["B"], "best_ask": best["S"], "error": error}


def case(name, items, cut=None, expected=None, **kw):
    data, _ = encode(items)
    want = model(items, cut)
    if expected is not None:
        assert want == expected, f"{name}: the hand-written answer and the model disagree:\n{want}"
    return fn(name, "parse_feed", data[:cut].hex() if cut is not None else data.hex(), expected=want, **kw)


def random_stream(rng, n, follow_up):
    """n items of realistic flow around a mid price, with references to dead ids, and in the follow-up also
    replaces, unknown types and messages with extra trailing bytes."""
    items, live, next_id = [], [], rng.randrange(1, 10**6)
    mid = rng.choice([-150, 0, 100, 25000, 2_000_000_000])
    ts = rng.randrange(10**12, 3 * 10**13)
    dead = []
    for _ in range(n):
        ts += rng.randrange(0, 5000)
        r = rng.random()
        extra = {"extra": bytes(rng.randrange(256) for _ in range(rng.randrange(1, 9)))} \
            if follow_up and rng.random() < 0.1 else None

        def done(*f):
            items.append(f + (extra,) if extra else f)

        if r < 0.05:        # a message for an order that is gone, or never existed (ids >= 2^62 are never added)
            oid = rng.choice(dead) if dead and rng.random() < 0.7 else rng.randrange(2**62, 2**63)
            kind = rng.choice("EXD")
            done(kind, ts, oid) if kind == "D" else done(kind, ts, oid, rng.randint(1, 100))
        elif follow_up and r < 0.10:
            items.append(("?", rng.choice(b"SPZRaq\x00\xff"), bytes(rng.randrange(256) for _ in range(rng.randrange(0, 40)))))
        elif not live or (r < 0.45 and len(live) < 400):     # a real book stays bounded: at most 400 live orders
            next_id += rng.randrange(1, 1000)
            side = rng.choice("BS")
            off = rng.randrange(1, 40)
            price = max(-2**31, min(2**31 - 1, mid - off if side == "B" else mid + off))
            qty = rng.randrange(1, 2**32) if rng.random() < 0.05 else rng.randrange(1, 5000)
            live.append([next_id, qty])
            done("A", ts, next_id, side, qty, price)
        else:
            k = rng.randrange(len(live))
            oid, left = live[k]
            r2 = rng.random()
            if follow_up and r2 < 0.15:
                next_id += rng.randrange(1, 1000)
                qty = rng.randrange(1, 5000)
                live[k] = [next_id, qty]
                dead.append(oid)
                done("U", ts, oid, next_id, qty, mid + rng.randrange(-40, 41))
            elif r2 < 0.45:
                live.pop(k)
                dead.append(oid)
                done("D", ts, oid)
            else:
                q = rng.randint(1, left) if rng.random() < 0.6 else left
                live[k][1] -= q
                if live[k][1] == 0:
                    live.pop(k)
                    dead.append(oid)
                done(rng.choice("EX"), ts, oid, q)
    return items


def tests():
    rng = random.Random(11)
    example = [("A", 1000, 7, "B", 300, -30), ("E", 1500, 7, 120), ("A", 2000, 8, "S", 50, -25)]
    t = [
        case("The worked example", example, expected={
            "events": [[1000, "A", 7, -30, 300], [1500, "E", 7, -30, 120], [2000, "A", 8, -25, 50]],
            "best_bid": [-30, 180], "best_ask": [-25, 50], "error": None}),
        case("The worked example without its last byte", example, cut=72, expected={
            "events": [[1000, "A", 7, -30, 300], [1500, "E", 7, -30, 120]],
            "best_bid": [-30, 180], "best_ask": None, "error": 47}),
        case("Empty input", [], expected={"events": [], "best_bid": None, "best_ask": None, "error": None}),
        case("Add, then delete", [("A", 5, 1, "S", 10, 101), ("A", 6, 2, "S", 4, 102), ("D", 9, 1)], expected={
            "events": [[5, "A", 1, 101, 10], [6, "A", 2, 102, 4], [9, "D", 1, 101, 10]],
            "best_bid": None, "best_ask": [102, 4], "error": None}),
        case("Partial cancel, then executions to zero remove the order",
             [("A", 1, 3, "B", 100, 50), ("X", 2, 3, 30), ("E", 3, 3, 60), ("E", 4, 3, 10), ("D", 5, 3)], expected={
                 "events": [[1, "A", 3, 50, 100], [2, "X", 3, 50, 30], [3, "E", 3, 50, 60], [4, "E", 3, 50, 10]],
                 "best_bid": None, "best_ask": None, "error": None}),
        case("Best levels add up the orders at the best price",
             [("A", 1, 10, "B", 5, 99), ("A", 2, 11, "B", 7, 100), ("A", 3, 12, "B", 8, 100),
              ("A", 4, 13, "S", 2, 103), ("A", 5, 14, "S", 9, 103), ("A", 6, 15, "S", 1, 104), ("E", 7, 11, 7)]),
        case("Signed prices: -1, the i32 minimum and maximum",
             [("A", 1, 1, "B", 1, -1), ("A", 2, 2, "B", 1, -2**31), ("A", 3, 3, "S", 1, 2**31 - 1),
              ("A", 4, 4, "S", 1, -2)], expected={
                 "events": [[1, "A", 1, -1, 1], [2, "A", 2, -2**31, 1], [3, "A", 3, 2**31 - 1, 1],
                            [4, "A", 4, -2, 1]],
                 "best_bid": [-1, 1], "best_ask": [-2, 1], "error": None}),
        case("Full-width fields: u48 timestamp, u32 quantity, large id",
             [("A", 2**48 - 1, 2**63 - 1, "S", 2**32 - 1, 7), ("E", 2**48 - 2, 2**63 - 1, 2**32 - 2)], expected={
                 "events": [[2**48 - 1, "A", 2**63 - 1, 7, 2**32 - 1], [2**48 - 2, "E", 2**63 - 1, 7, 2**32 - 2]],
                 "best_bid": None, "best_ask": [7, 1], "error": None}),
        case("Messages for unknown ids are ignored",
             [("E", 1, 99, 5), ("A", 2, 1, "B", 10, 20), ("X", 3, 2, 1), ("D", 4, 1), ("E", 5, 1, 3), ("D", 6, 1)],
             expected={"events": [[2, "A", 1, 20, 10], [4, "D", 1, 20, 10]],
                       "best_bid": None, "best_ask": None, "error": None}),
    ]
    one = [("A", 1, 1, "B", 10, 20)]
    stray = encode(one)[0] + b"\x00"
    t.append(fn("One stray byte where a length prefix should be", "parse_feed", stray.hex(),
                expected={"events": [[1, "A", 1, 20, 10]], "best_bid": [20, 10], "best_ask": None, "error": 26}))
    t += [
        case("A body cut short", [("A", 1, 1, "B", 10, 20), ("D", 2, 1)], cut=26 + 10, expected={
            "events": [[1, "A", 1, 20, 10]], "best_bid": [20, 10], "best_ask": None, "error": 26}),
        case("Length 0 is malformed: parsing stops", [("A", 1, 1, "S", 3, 9), ("bad", b"\x00\x00"), ("D", 2, 1)],
             expected={"events": [[1, "A", 1, 9, 3]], "best_bid": None, "best_ask": [9, 3], "error": 26}),
        case("A length below the type's size is malformed",
             [("A", 1, 1, "S", 3, 9), ("bad", struct.pack(">H", 15) + body(("E", 2, 1, 1))[:15]), ("D", 3, 1)],
             expected={"events": [[1, "A", 1, 9, 3]], "best_bid": None, "best_ask": [9, 3], "error": 26}),
    ]
    for n, cut in [(300, None), (1500, "random"), (4000, None), (2500, "bad")]:
        items = random_stream(rng, n, follow_up=False)
        c = None
        if cut == "random":         # inside the body of a message in the second half
            data, offsets = encode(items)
            k = rng.randrange(n // 2, n)
            c = offsets[k] + rng.randrange(3, len(frame(items[k])))
        elif cut == "bad":
            k = rng.randrange(n // 2, n)
            items.insert(k, ("bad", rng.choice([b"\x00\x00", struct.pack(">H", 10) + body(("D", 1, 1))[:10]])))
        t.append(case(f"Random stream of {n} messages" + (" cut inside a message" if cut == "random" else
                      " with a malformed message" if cut == "bad" else ""), items, cut=c, hidden=True))

    # follow-up: replace, unknown types, longer messages
    t += [
        case("Follow-up: replace moves an order and keeps its side",
             [("A", 1, 1, "B", 10, 100), ("A", 2, 2, "B", 5, 101), ("U", 3, 2, 3, 8, 99), ("U", 4, 1, 4, 2, 98)],
             expected={"events": [[1, "A", 1, 100, 10], [2, "A", 2, 101, 5], [3, "U", 3, 99, 8], [4, "U", 4, 98, 2]],
                       "best_bid": [99, 8], "best_ask": None, "error": None}, tag="Follow-up"),
        case("Follow-up: replace of an unknown id is ignored",
             [("A", 1, 1, "S", 10, 100), ("U", 2, 9, 10, 5, 101), ("U", 3, 1, 2, 4, 102), ("U", 4, 1, 3, 4, 103)],
             expected={"events": [[1, "A", 1, 100, 10], [3, "U", 2, 102, 4]],
                       "best_bid": None, "best_ask": [102, 4], "error": None}, tag="Follow-up"),
        case("Follow-up: unknown types are skipped by their length",
             [("?", ord("S"), b"\x00\x00\x00\x00\x00\x01O"), ("A", 1, 1, "B", 10, 100), ("?", ord("P"), b""),
              ("?", ord("Z"), bytes(range(40))), ("E", 2, 1, 4)],
             expected={"events": [[1, "A", 1, 100, 10], [2, "E", 1, 100, 4]],
                       "best_bid": [100, 6], "best_ask": None, "error": None}, tag="Follow-up"),
        case("Follow-up: extra bytes after the known fields are skipped",
             [("A", 1, 1, "B", 10, 100, {"extra": b"\x41\x00\x18"}), ("X", 2, 1, 3, {"extra": b"\xff" * 9}),
              ("D", 3, 1, {"extra": b"\x00"}), ("A", 4, 2, "S", 1, 5)],
             expected={"events": [[1, "A", 1, 100, 10], [2, "X", 1, 100, 3], [3, "D", 1, 100, 7], [4, "A", 2, 5, 1]],
                       "best_bid": None, "best_ask": [5, 1], "error": None}, tag="Follow-up"),
        case("Follow-up: an unknown type still needs a length that fits",
             [("A", 1, 1, "B", 10, 100), ("?", ord("Q"), bytes(30))], cut=26 + 2 + 20, expected={
                 "events": [[1, "A", 1, 100, 10]], "best_bid": [100, 10], "best_ask": None, "error": 26},
             tag="Follow-up"),
    ]
    for n, cut in [(800, None), (3000, "random"), (5000, None)]:
        items = random_stream(rng, n, follow_up=True)
        c = rng.randrange(len(encode(items)[0])) if cut else None
        t.append(case(f"Follow-up: random stream of {n} messages" + (" cut at a random byte" if cut else ""),
                      items, cut=c, tag="Follow-up", hidden=True))
    return t


def scale(n):
    """n messages of ordinary flow: a repeating pattern of adds, executions, cancels, replaces, deletes and an
    unknown type, with fresh ids, so the book stays small and the stream grows with n. A parser that copies or
    erases the rest of the buffer for every message does O(n) work per message and shows as O(n^2)."""
    frames, oid, ts = [], 1, 10**12
    for k in range(n // 8 + 1):
        p = 1000 + k % 50
        pattern = [("A", ts, oid, "B", 100, p), ("A", ts + 1, oid + 1, "S", 80, p + 3), ("E", ts + 2, oid, 30),
                   ("X", ts + 3, oid + 1, 20), ("U", ts + 4, oid + 1, oid + 2, 50, p + 2), ("D", ts + 5, oid),
                   ("?", ord("S"), b"\x00" * 6), ("D", ts + 6, oid + 2)]
        frames += [frame(it) for it in pattern]
        oid, ts = oid + 3, ts + 10
    return fn(f"n={n}", "parse_feed", b"".join(frames[:n]).hex())


SCALE = {"sizes": [8000, 16000, 32000, 64000, 128000, 256000, 512000], "label": "n = messages in the stream",
         "per_op": False, "max_single": 0.25}
