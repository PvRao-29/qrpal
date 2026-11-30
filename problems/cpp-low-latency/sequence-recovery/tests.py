"""Tests for gap recovery on a sequenced feed.

Every expected value is pinned from model() below: the held messages in a Python dict, and a window move done by
walking the held numbers in sorted order (deliver each one, declare the stretch before it lost). That is a
different formulation from the ring of slots in solution.cpp; it was also checked, on thousands of short random
streams, against a third version that applies the statement's step 3 literally, one number at a time.
"""
import random

from engine.spec import cls


def model(first, window, ops):
    nxt, held, lost, out = first, {}, [], []

    def lose(a, b):
        if lost and lost[-1][1] == a - 1:
            lost[-1][1] = b
        else:
            lost.append([a, b])

    def deliver(got):
        nonlocal nxt
        while nxt in held:
            got.append(held.pop(nxt))
            nxt += 1

    for method, args in ops:
        if method == "on_message":
            seq, payload = args
            if seq < nxt or seq in held:
                out.append([])
                continue
            got = []
            if seq >= nxt + window:
                target = seq - window + 1
                for k in sorted(k for k in held if k < target):
                    if k > nxt:
                        lose(nxt, k - 1)
                    got.append(held.pop(k))
                    nxt = k + 1
                if nxt < target:
                    lose(nxt, target - 1)
                nxt = target
            held[seq] = payload
            deliver(got)
            out.append(got)
        elif method == "next_expected":
            out.append(nxt)
        elif method == "lost":
            out.append([list(r) for r in lost])
        elif method == "skip_gap":
            got = []
            if held:
                h = min(held)
                if h > nxt:
                    lose(nxt, h - 1)
                nxt = h
                deliver(got)
            out.append(got)
        else:
            raise ValueError(method)
    return out


def script(name, first, window, steps, **kw):
    """A test written out by hand: steps are (method, args, expected result)."""
    ops = [[m, a] for m, a, _ in steps]
    expected = [e for _, _, e in steps]
    got = model(first, window, ops)
    assert got == expected, f"{name}: the hand-written answers and the model disagree: {got}"
    return cls(name, "SequenceRecovery", [first, window], ops, expected=expected, **kw)


def modelled(name, first, window, ops, **kw):
    return cls(name, "SequenceRecovery", [first, window], ops, expected=model(first, window, ops), **kw)


def feed(rng, first, n, reorder, dup=0.05, drop=0.03, jump=0.0, skips=0.0):
    """A lossy, reordered, duplicated stream of about n messages starting at `first`, with queries mixed in.
    reorder: how far a message can be delayed; jump: chance of a reconnect that skips ahead by up to 10^12."""
    seqs, s = [], first
    for _ in range(n):
        if rng.random() < jump:
            s += rng.choice([rng.randint(1, 50), rng.randint(10**3, 10**6), rng.randint(10**9, 10**12)])
        if rng.random() >= drop:
            seqs.append(s)
        s += 1
    keyed = sorted((k + rng.random() * reorder, x) for k, x in enumerate(seqs))
    ops = []
    for _, x in keyed:
        ops.append(["on_message", [x, rng.randint(-10**12, 10**12)]])
        if rng.random() < dup:
            ops.append(["on_message", [x, rng.randint(-10**12, 10**12)]])
        r = rng.random()
        if r < 0.03:
            ops.append(["next_expected", []])
        elif r < 0.04:
            ops.append(["lost", []])
        elif r < 0.04 + skips:
            ops.append(["skip_gap", []])
    ops += [["next_expected", []], ["lost", []]]
    return ops


def tests():
    rng = random.Random(8)
    t = [
        script("The example", 100, 4, [
            ("on_message", [100, 7], [7]),
            ("on_message", [102, 9], []), ("on_message", [103, 4], []), ("on_message", [101, 8], [8, 9, 4]),
            ("on_message", [101, 8], []), ("on_message", [106, 1], []), ("on_message", [109, 5], [1]),
            ("next_expected", [], 107), ("on_message", [105, 3], []), ("lost", [], [[104, 105]])]),
        script("In order: everything goes straight through", 0, 3, [
            ("on_message", [0, 10], [10]), ("on_message", [1, 11], [11]), ("on_message", [2, -12], [-12]),
            ("next_expected", [], 3), ("lost", [], [])]),
        script("Duplicates: the first copy wins", 5, 4, [
            ("on_message", [7, 1], []), ("on_message", [7, 2], []), ("on_message", [6, 3], []),
            ("on_message", [5, 4], [4, 3, 1]), ("on_message", [6, 9], []), ("on_message", [5, 9], []),
            ("next_expected", [], 8)]),
        script("Exactly at the window edge", 0, 3, [
            ("on_message", [2, 20], []), ("on_message", [1, 10], []), ("next_expected", [], 0),
            ("on_message", [3, 30], [10, 20, 30]), ("lost", [], [[0, 0]]), ("next_expected", [], 4)]),
        script("The window moves before the new message is stored", 0, 3, [
            ("on_message", [1, 10], []), ("on_message", [4, 40], [10]), ("lost", [], [[0, 0]]),
            ("next_expected", [], 2), ("on_message", [2, 20], [20]), ("on_message", [3, 30], [30, 40])]),
        script("Window 1 never waits", 10, 1, [
            ("on_message", [12, 5], [5]), ("lost", [], [[10, 11]]), ("on_message", [11, 6], []),
            ("on_message", [13, 7], [7]), ("on_message", [15, 8], [8]), ("lost", [], [[10, 11], [14, 14]])]),
        script("Losses next to each other merge", 0, 2, [
            ("on_message", [2, 1], []), ("lost", [], [[0, 0]]), ("on_message", [3, 2], [1, 2]),
            ("lost", [], [[0, 1]]), ("on_message", [6, 3], []), ("on_message", [7, 4], [3, 4]),
            ("lost", [], [[0, 1], [4, 5]]), ("next_expected", [], 8)]),
        script("A jump of 10^12 is one range", 1000, 8, [
            ("on_message", [1001, 1], []), ("on_message", [1003, 3], []),
            ("on_message", [1000000001000, 9], [1, 3]), ("next_expected", [], 1000000000993),
            ("lost", [], [[1000, 1000], [1002, 1002], [1004, 1000000000992]]),
            ("on_message", [1000000000993, 8], [8]), ("next_expected", [], 1000000000994)]),
        modelled("Reordered stream, window 16", 0, 16, feed(rng, 0, 3000, reorder=8), hidden=True),
        modelled("Reordering wider than the window", 500, 8, feed(rng, 500, 3000, reorder=20), hidden=True),
        modelled("Window 1", 7, 1, feed(rng, 7, 2000, reorder=3), hidden=True),
        modelled("Reconnects and big jumps", 10**6, 64, feed(rng, 10**6, 4000, reorder=40, jump=0.002),
                 hidden=True),
        modelled("A long stream, window 1000", 0, 1000, feed(rng, 0, 60000, reorder=600, drop=0.001),
                 hidden=True),

        script("Follow-up: skip_gap", 100, 4, [
            ("on_message", [100, 7], [7]), ("on_message", [102, 9], []), ("on_message", [103, 4], []),
            ("on_message", [101, 8], [8, 9, 4]), ("on_message", [106, 1], []), ("on_message", [109, 5], [1]),
            ("skip_gap", [], [5]), ("lost", [], [[104, 105], [107, 108]]), ("next_expected", [], 110)],
            tag="Follow-up"),
        script("Follow-up: skip_gap with nothing held", 0, 5, [
            ("skip_gap", [], []), ("on_message", [0, 1], [1]), ("skip_gap", [], []), ("next_expected", [], 1),
            ("lost", [], [])], tag="Follow-up"),
        script("Follow-up: skip_gap delivers a run", 0, 10, [
            ("on_message", [3, 3], []), ("on_message", [4, 4], []), ("on_message", [6, 6], []),
            ("skip_gap", [], [3, 4]), ("lost", [], [[0, 2]]), ("skip_gap", [], [6]),
            ("lost", [], [[0, 2], [5, 5]]), ("on_message", [5, 5], []), ("next_expected", [], 7)], tag="Follow-up"),
        modelled("Follow-up: random stream with timeouts", 0, 32,
                 feed(rng, 0, 4000, reorder=24, skips=0.02), tag="Follow-up", hidden=True),
        modelled("Follow-up: jumps and timeouts", 42, 16,
                 feed(rng, 42, 4000, reorder=30, jump=0.003, skips=0.01), tag="Follow-up", hidden=True),
    ]
    return t


def scale(n):
    """A stream of 4n numbers whose window is n/4: in each block of n/8 numbers the first one arrives last, so
    the handler holds a whole block, then delivers it at once. One number in 50 never arrives. The window grows
    with n, so a design that searches its held messages pays for their number."""
    rng = random.Random(n)
    window, block = n // 4, n // 8
    ops = []
    for start in range(0, 4 * n, block):
        nums = [s for s in range(start + 1, start + block) if rng.random() > 0.02] + [start]
        ops += [["on_message", [s, s]] for s in nums]
    return cls(f"n={n}", "SequenceRecovery", [0, window], ops)


SCALE = {"sizes": [2000, 4000, 8000, 16000, 32000, 64000],
         "label": "n (4n messages, window n/4)", "per_op": True, "max_single": 0.25}
