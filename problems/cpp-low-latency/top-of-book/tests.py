"""Tests for the L2 book.

Every expected value is pinned from model() below: one Python dict per side (price -> quantity), with the best
price found by max() / min() over the keys and deeper levels by sorting them. It is slow and obvious and shares
nothing with the array-and-best-index design of solution.cpp, so validation checks the C++ reference against an
independent implementation.
"""
import random

from engine.spec import cls


def model(lo, hi, ops):
    book, out = {"B": {}, "S": {}}, []

    def ordered(side):
        return sorted(book[side], reverse=(side == "B"))

    for method, args in ops:
        if method == "update":
            side, price, qty = args
            assert lo <= price <= hi and qty >= 0
            if qty > 0:
                book[side][price] = qty
            else:
                book[side].pop(price, None)
            out.append(None)
        elif method == "best_bid":
            out.append(max(book["B"]) if book["B"] else None)
        elif method == "best_ask":
            out.append(min(book["S"]) if book["S"] else None)
        elif method == "spread":
            out.append(min(book["S"]) - max(book["B"]) if book["B"] and book["S"] else None)
        elif method == "level":
            side, k = args
            levels = ordered(side)
            out.append([levels[k], book[side][levels[k]]] if k < len(levels) else None)
        elif method == "depth_within":
            side, ticks = args
            if not book[side]:
                out.append(0)
            elif side == "B":
                best = max(book["B"])
                out.append(sum(q for p, q in book["B"].items() if p >= best - ticks))
            else:
                best = min(book["S"])
                out.append(sum(q for p, q in book["S"].items() if p <= best + ticks))
        else:
            raise ValueError(method)
    return out


def script(name, lo, hi, steps, **kw):
    """A test written out by hand: steps are (method, args, expected result)."""
    ops = [[m, a] for m, a, _ in steps]
    expected = [e for _, _, e in steps]
    got = model(lo, hi, ops)
    assert got == expected, f"{name}: the hand-written answers and the model disagree: {got}"
    return cls(name, "L2Book", [lo, hi], ops, expected=expected, **kw)


def modelled(name, lo, hi, ops, **kw):
    return cls(name, "L2Book", [lo, hi], ops, expected=model(lo, hi, ops), **kw)


def U(side, price, qty):
    return ("update", [side, price, qty], None)


FIVE = [U("B", 150, 10), U("B", 149, 5), U("B", 145, 8), U("S", 152, 7), U("S", 155, 3)]
PART_1 = ["best_bid", "best_ask", "spread"]
ALL = PART_1 + ["level", "depth_within"]


def random_ops(rng, n, lo, hi, queries, near=0.9):
    """n calls: updates around a drifting mid price (mostly near the touch, sometimes anywhere in the band, a third
    of them removals), mixed with queries."""
    ops, mid = [], (lo + hi) // 2
    for _ in range(n):
        if rng.random() < 0.02:
            mid = min(hi - 5, max(lo + 5, mid + rng.randint(-3, 3)))
        if rng.random() < 0.6:
            side = rng.choice("BS")
            if rng.random() < near:
                gap = int(rng.expovariate(0.4))
                price = mid - 1 - gap if side == "B" else mid + 1 + gap
                price = min(hi, max(lo, price))
            else:
                price = rng.randint(lo, hi)
            qty = 0 if rng.random() < 0.35 else rng.choice([rng.randint(1, 500), rng.randint(1, 10**12)])
            ops.append(["update", [side, price, qty]])
        else:
            m = rng.choice(queries)
            if m == "level":
                ops.append([m, [rng.choice("BS"), rng.choice([0, 0, 1, 2, 5, rng.randint(0, 40)])]])
            elif m == "depth_within":
                ops.append([m, [rng.choice("BS"), rng.choice([0, 1, 3, 10, rng.randint(0, hi - lo + 2)])]])
            else:
                ops.append([m, []])
    return ops


def tests():
    rng = random.Random(5)
    t = [
        script("The example", 100, 200, FIVE + [
            ("best_bid", [], 150), ("best_ask", [], 152), ("spread", [], 2),
            U("B", 150, 0), ("best_bid", [], 149), U("B", 149, 0), ("best_bid", [], 145),
            U("S", 152, 4), ("best_ask", [], 152), U("B", 153, 2), ("best_bid", [], 153), ("spread", [], -1)]),
        script("An empty book", 0, 10, [
            ("best_bid", [], None), ("best_ask", [], None), ("spread", [], None),
            U("B", 5, 1), ("spread", [], None), ("best_ask", [], None), ("best_bid", [], 5)]),
        script("An update replaces, it does not add", 0, 10, [
            U("S", 7, 100), U("S", 7, 30), U("S", 8, 1), U("S", 7, 0), ("best_ask", [], 8), U("S", 7, 5),
            ("best_ask", [], 7)]),
        script("Removing a level that is not there", 0, 10, [
            U("B", 3, 0), ("best_bid", [], None), U("B", 4, 9), U("B", 6, 0), U("B", 2, 0), ("best_bid", [], 4)]),
        script("The next best level is far away", 0, 100000, [
            U("B", 99000, 1), U("B", 3, 2), U("S", 99999, 4), U("S", 99001, 1), U("B", 99000, 0),
            ("best_bid", [], 3), U("S", 99001, 0), ("best_ask", [], 99999), ("spread", [], 99996),
            U("B", 3, 0), ("best_bid", [], None), U("S", 99999, 0), ("best_ask", [], None)]),
        script("Band edges and negative prices", -50, 50, [
            U("B", -50, 7), U("S", 50, 9), ("spread", [], 100), U("B", 50, 1), ("best_bid", [], 50),
            ("spread", [], 0), U("B", 50, 0), ("best_bid", [], -50), U("S", -50, 2), ("best_ask", [], -50),
            ("spread", [], 0), U("S", -50, 0), U("S", 50, 0), ("best_ask", [], None)]),
        script("A side emptied and rebuilt", 0, 20, [
            U("S", 10, 1), U("S", 11, 1), U("S", 10, 0), U("S", 11, 0), ("best_ask", [], None),
            U("S", 15, 3), ("best_ask", [], 15), U("S", 12, 3), ("best_ask", [], 12), U("S", 12, 0),
            ("best_ask", [], 15)]),
        script("A one-tick band", 7, 7, [
            U("B", 7, 1), U("S", 7, 1), ("spread", [], 0), U("B", 7, 0), ("best_bid", [], None)]),
        modelled("Random flow near the touch", 1000, 3000, random_ops(rng, 5000, 1000, 3000, PART_1), hidden=True),
        modelled("Random flow over the whole band", 0, 300, random_ops(rng, 5000, 0, 300, PART_1, near=0.3),
                 hidden=True),
        modelled("A wide band, sparse levels", -500000, 500000,
                 random_ops(rng, 3000, -500000, 500000, PART_1, near=0.5), hidden=True),
        modelled("A long stream near the touch", 0, 100000, random_ops(rng, 60000, 0, 100000, PART_1), hidden=True),

        script("Follow-up: deeper levels", 100, 200, FIVE + [
            ("level", ["B", 0], [150, 10]), ("level", ["B", 1], [149, 5]), ("level", ["B", 2], [145, 8]),
            ("level", ["B", 3], None), ("level", ["S", 1], [155, 3]), ("level", ["S", 2], None),
            ("depth_within", ["B", 1], 15), ("depth_within", ["S", 3], 10), ("depth_within", ["S", 0], 7),
            ("depth_within", ["B", 4], 15), ("depth_within", ["B", 5], 23)], tag="Follow-up"),
        script("Follow-up: empty sides", 0, 10, [
            ("level", ["B", 0], None), ("depth_within", ["S", 5], 0), U("S", 4, 2), ("level", ["S", 0], [4, 2]),
            ("level", ["S", 1], None), ("depth_within", ["S", 1000000], 2), ("depth_within", ["B", 3], 0)],
            tag="Follow-up"),
        script("Follow-up: depth runs into the band edge", 0, 10, [
            U("B", 1, 5), U("B", 0, 6), U("S", 9, 1), U("S", 10, 2), ("depth_within", ["B", 4], 11),
            ("depth_within", ["S", 4], 3), ("level", ["B", 1], [0, 6]), ("level", ["S", 1], [10, 2])],
            tag="Follow-up"),
        modelled("Follow-up: random flow with deep queries", 0, 2000, random_ops(rng, 6000, 0, 2000, ALL),
                 tag="Follow-up", hidden=True),
        modelled("Follow-up: random flow over a small band", 0, 60, random_ops(rng, 4000, 0, 60, ALL, near=0.4),
                 tag="Follow-up", hidden=True),
    ]
    return t


def scale(n):
    """A book with n levels on each side (every other tick, in a band of 4n ticks), then n operations near the
    touch: replace, remove and re-add levels within a few ticks of the best, and read the top after each one.
    The band and the number of levels both grow with n, so a design that searches or shifts its levels on each
    update pays for it."""
    rng = random.Random(n)
    mid = 2 * n
    ops = [["update", ["B", mid - 2 * k, 1 + k % 7]] for k in range(1, n + 1)]
    ops += [["update", ["S", mid + 2 * k, 1 + k % 5]] for k in range(1, n + 1)]
    for _ in range(n):
        side = rng.choice("BS")
        gap = rng.randrange(6)
        price = mid - 1 - gap if side == "B" else mid + 1 + gap
        ops.append(["update", [side, price, 0 if rng.random() < 0.4 else rng.randint(1, 100)]])
        ops.append([rng.choice(["best_bid", "best_ask", "spread"]), []])
    return cls(f"n={n}", "L2Book", [0, 4 * n], ops)


SCALE = {"sizes": [2000, 4000, 8000, 16000, 32000, 64000],
         "label": "n = levels per side (then n updates near the touch)", "per_op": True, "max_single": 0.25}
