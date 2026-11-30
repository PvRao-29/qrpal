"""Independent oracle for volatility-drag.

- annual_vol: the sample variance by the pairwise identity sum_{i<j} (r_i - r_j)^2 / (n (n - 1)) in exact fractions,
  times P, square root at 40 digits;
- up_down_net: (1 + x)(1 - x) - 1 exactly (no cancellation in exact arithmetic);
- geometric_mean_return: bisection on n ln(1 + g) = sum ln(1 + r) (equivalently (1 + g)^n = product) at 50 digits;
- drag_estimate: mean - sd^2 / 2 exactly.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def annual_vol(returns, periods_per_year):
    n = len(returns)
    if n < 2:
        return None
    R = [F(r) for r in returns]
    var = sum((R[i] - R[j]) ** 2 for i in range(n) for j in range(i + 1, n)) / (n * (n - 1)) * F(periods_per_year)
    with localcontext() as c:
        c.prec = 40
        return float(D(var.numerator).sqrt() / D(var.denominator).sqrt())


def up_down_net(x):
    x = F(x)
    return float((1 + x) * (1 - x) - 1)


def geometric_mean_return(returns):
    n = len(returns)
    if n == 0 or min(returns) <= -1:
        return None
    with localcontext() as c:
        c.prec = 50
        target = sum((1 + D(repr(float(r)))).ln() for r in returns)
        lo, hi = D("-0.9999999999999"), D(10)
        for _ in range(260):
            mid = (lo + hi) / 2
            if n * (1 + mid).ln() < target:
                lo = mid
            else:
                hi = mid
        return float((lo + hi) / 2)


def drag_estimate(mean, sd):
    return float(F(mean) - F(sd) ** 2 / 2)


def covers(t):
    return t["call"] != "annual_vol" or len(t["args"][0]) <= 1500
