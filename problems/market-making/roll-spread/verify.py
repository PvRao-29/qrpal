"""Independent oracle for roll-spread: enumerate the trade directions instead of using the formula.

The changes d_{t-1}, d_t depend on three independent signs (q_{t-2}, q_{t-1}, q_t), equally likely; enumerating the 8
triples gives E[d_t d_{t-1}], E[d], Var(d) exactly. The random-walk innovations add sigma^2 to Var(d) and nothing to
the covariance (they are independent of everything else). roll_spread computes the sample autocovariance exactly
(inputs read as the decimals they are written as) and inverts the enumerated model by bisection on s.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from itertools import product


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _moments(s):
    h = s / 2
    trip = list(product((-1, 1), repeat=3))
    d1 = [h * (b - a) for a, b, _ in trip]           # d_{t-1}
    d2 = [h * (c - b) for _, b, c in trip]           # d_t
    e = lambda xs: sum(xs, F(0)) / 8
    cov = e([x * y for x, y in zip(d1, d2)]) - e(d1) * e(d2)
    var = e([x * x for x in d2]) - e(d2) ** 2
    return cov, var


def bounce_autocov(spread):
    return float(_moments(_q(spread))[0])


def roll_spread(prices):
    n = len(prices)
    if n < 3:
        return None
    P = [_q(p) for p in prices]
    d = [P[i] - P[i - 1] for i in range(1, n)]
    g = sum((d[i] * d[i - 1] for i in range(1, n - 1)), F(0)) / (n - 2)
    if g >= 0:
        return None
    lo, hi = F(0), F(1)
    while _moments(hi)[0] > g:
        hi *= 2
    for _ in range(200):
        mid = (lo + hi) / 2
        if _moments(mid)[0] > g:
            lo = mid
        else:
            hi = mid
    return float((lo + hi) / 2)


def change_autocorr(spread, sigma):
    cov, var = _moments(_q(spread))
    var += _q(sigma) ** 2
    if var == 0:
        return None
    return float(cov / var)
