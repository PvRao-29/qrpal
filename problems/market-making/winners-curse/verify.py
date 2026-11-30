"""Independent oracle for the winner's curse, exact (inputs read as the decimals they are written as).

- expected profit: integrate (m v - b) over the accepted values v in [lo, min(b, hi)] against the uniform density,
  with the trapezoid rule (exact: the integrand is linear in v);
- best bid: on [lo, hi] the expected profit is a quadratic in b; compare its value at both ends and at its vertex
  (found from three exact evaluations) if the vertex is inside, keeping the smallest bid among exact ties.
"""
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _profit(lo, hi, m, b):
    top = min(b, hi)
    if top <= lo:
        return F(0)
    f = lambda v: m * v - b
    return (top - lo) * (f(lo) + f(top)) / 2 / (hi - lo)


def expected_profit(lo, hi, multiplier, bid):
    return float(_profit(_q(lo), _q(hi), _q(multiplier), _q(bid)))


def optimal_bid(lo, hi, multiplier):
    lo, hi, m = _q(lo), _q(hi), _q(multiplier)
    P = lambda b: _profit(lo, hi, m, b)
    c0, c1, c2 = lo, (lo + hi) / 2, hi
    p0, p1, p2 = P(c0), P(c1), P(c2)
    # quadratic through (c0, p0), (c1, p1), (c2, p2); its vertex
    h = c1 - c0
    curv = (p2 - 2 * p1 + p0) / (2 * h * h)
    cands = [lo, hi]
    if curv != 0:
        slope0 = (p1 - p0) / h - curv * h          # derivative at c0
        vertex = c0 - slope0 / (2 * curv)
        if lo < vertex < hi:
            cands.append(vertex)
    best = max(P(b) for b in cands)
    b = min(c for c in cands if P(c) == best)
    return float(b) if b.denominator != 1 or isinstance(lo, F) else b
