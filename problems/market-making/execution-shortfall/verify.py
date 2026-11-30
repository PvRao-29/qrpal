"""Independent oracle for execution-shortfall.

- optimal duration by bisection on the derivative of a/T + bT (60-digit decimals), the shortfall evaluated there;
- best duration from exact sums of the two curves (inputs read as the decimals they are written as, so ties in the
  data are exact ties), first position among the minima;
- impact exponent: OLS slope by Cramer's rule on the raw normal equations of log impact on log size, with 60-digit
  logarithms.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _d(x):
    return D(repr(float(x)))


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _opt(a, b):
    A, B = _d(a), _d(b)
    lo, hi = D(0), D(1)
    while -A / (hi * hi) + B < 0:
        hi *= 2
    lo = hi / 2 if hi > 1 else D("1e-30")
    while -A / (lo * lo) + B > 0:
        lo /= 2
    for _ in range(250):
        mid = (lo + hi) / 2
        if -A / (mid * mid) + B < 0:
            lo = mid
        else:
            hi = mid
    T = (lo + hi) / 2
    return T, A / T + B * T


def optimal_duration(a, b):
    with localcontext() as c:
        c.prec = 60
        return float(_opt(a, b)[0])


def min_shortfall(a, b):
    with localcontext() as c:
        c.prec = 60
        return float(_opt(a, b)[1])


def best_duration(impact, alpha_loss):
    tot = [_q(i) + _q(a) for i, a in zip(impact, alpha_loss)]
    return tot.index(min(tot)) + 1


def impact_exponent(sizes, impacts):
    if len(set(sizes)) < 2:
        return None
    with localcontext() as c:
        c.prec = 60
        xs, ys = [_d(s).ln() for s in sizes], [_d(v).ln() for v in impacts]
        n = len(xs)
        sx, sy, sxx, sxy = sum(xs), sum(ys), sum(x * x for x in xs), sum(x * y for x, y in zip(xs, ys))
        return float((n * sxy - sx * sy) / (n * sxx - sx * sx))
