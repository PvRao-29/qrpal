"""Independent oracle for variance-ratio-test, in exact fractions.

A sliding window sum (add the incoming return, drop the outgoing one) gives every overlapping k-period return
exactly; sigma2_a and sigma2_c follow the statement's definitions exactly (no prefix-sum differences, no
deviations from a running mean). The z-statistic's square root is taken at 40 digits.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _ratio(returns, k):
    T = len(returns)
    if k < 1 or k >= T or max(returns) == min(returns):
        return None
    R = [F(r) for r in returns]
    mu = sum(R) / T
    var_a = sum((r - mu) ** 2 for r in R) / (T - 1)
    window = sum(R[:k])
    total = (window - k * mu) ** 2
    for t in range(k, T):
        window += R[t] - R[t - k]
        total += (window - k * mu) ** 2
    m = k * (T - k + 1) * (1 - F(k, T))
    return (total / m) / var_a


def variance_ratio(returns, k):
    v = _ratio(returns, k)
    return None if v is None else float(v)


def vr_z_stat(returns, k):
    v = _ratio(returns, k)
    if v is None or k < 2:
        return None
    T = len(returns)
    var = F(2 * (2 * k - 1) * (k - 1), 3 * k * T)
    with localcontext() as c:
        c.prec = 40
        return float(D((v - 1).numerator) / D((v - 1).denominator) / (D(var.numerator) / D(var.denominator)).sqrt())
