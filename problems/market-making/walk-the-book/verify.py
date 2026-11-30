"""Independent oracle for walk-the-book, in exact arithmetic (inputs read as the decimals they are written as).

fill: the cumulative cost curve C(q) is piecewise linear in the quantity; the average price is C(q') / q' with q' the
quantity actually available. max_qty_within: bisection on q (slippage never decreases as the order walks the book)
with an exact slippage check at each probe, plus the statement's end cases (0 if even a sliver breaks the limit, the
whole book if all of it fits). Covers books of up to 2000 levels.
"""
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _cost(levels, q):
    left, cost = q, F(0)
    for price, size in levels:
        take = min(_q(size), left)
        cost += _q(price) * take
        left -= take
        if left <= 0:
            break
    return cost, q - max(left, F(0))


def _num(v):
    return int(v) if isinstance(v, F) and v.denominator == 1 else float(v)


def fill(levels, qty):
    total = sum((_q(s) for _, s in levels), F(0))
    q = min(_q(qty), total)
    if q <= 0:
        return [None, 0]
    cost, got = _cost(levels, q)
    return [float(cost / got), _num(got) if isinstance(qty, int) else float(got)]


def _slip(levels, q, mid):
    cost, got = _cost(levels, q)
    side = 1 if _q(levels[0][0]) > mid else -1
    return side * (cost / got - mid) / mid * 10000


def slippage_bps(levels, qty, mid):
    a = fill(levels, qty)
    if a[0] is None:
        return None
    total = sum((_q(s) for _, s in levels), F(0))
    return float(_slip(levels, min(_q(qty), total), _q(mid)))


def max_qty_within(levels, limit_bps, mid):
    if not levels:
        return 0.0
    m, lim = _q(mid), _q(limit_bps)
    total = sum((_q(s) for _, s in levels), F(0))
    if _slip(levels, total, m) <= lim:
        return float(total)
    tiny = total / 10 ** 30
    if _slip(levels, tiny, m) > lim:
        return 0.0
    lo, hi = tiny, total
    for _ in range(120):
        mid_q = (lo + hi) / 2
        if _slip(levels, mid_q, m) <= lim:
            lo = mid_q
        else:
            hi = mid_q
    return float((lo + hi) / 2)


def covers(t):
    return len(t["args"][0]) <= 2000
