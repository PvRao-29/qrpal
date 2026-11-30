"""Independent oracle for compounding.

Exact fractions where possible: (1 + apr/m)^m - 1, the product of growth factors minus one, (1 + x)(1 - x) - 1.
Exponentials and logarithms in 50-digit decimals; the doubling time by bisection on e^{rate t} = 2 instead of
ln 2 / rate.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _d(x):
    return D(repr(float(x)))


def effective_rate(apr, m):
    return float((1 + F(apr) / m) ** m - 1)


def continuous_rate(apr):
    with localcontext() as c:
        c.prec = 50
        return float(_d(apr).exp() - 1)


def doubling_time(rate):
    if rate <= 0:
        return None
    with localcontext() as c:
        c.prec = 50
        r, lo, hi = _d(rate), D(0), D(1)
        while (r * hi).exp() < 2:
            hi *= 2
        for _ in range(200):
            mid = (lo + hi) / 2
            if (r * mid).exp() < 2:
                lo = mid
            else:
                hi = mid
        return float((lo + hi) / 2)


def log_return(simple):
    with localcontext() as c:
        c.prec = 50
        return float((1 + _d(simple)).ln())


def total_simple_return(returns):
    g = F(1)
    for r in returns:
        g *= 1 + F(r)
    return float(g - 1)


def up_then_down(x):
    x = F(x)
    return float((1 + x) * (1 - x) - 1)
