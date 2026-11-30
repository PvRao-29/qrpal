"""Geometric series and what they price.

Finite sum: S = a + a r + ... + a r^(n-1). Multiply by r and subtract: S (1 - r) = a (1 - r^n), so
S = a (1 - r^n) / (1 - r) for r != 1, and S = a n for r = 1.

Infinite sum: r^n -> 0 exactly when |r| < 1, leaving a / (1 - r). Otherwise the terms do not shrink: None.

Weighted sum: differentiate sum_{k>=0} r^k = 1 / (1 - r) to get sum k r^(k-1) = 1 / (1 - r)^2, then multiply
by r: sum_{k>=1} k r^k = r / (1 - r)^2.

Annuity: n payments discounted at `rate` per period is a geometric sum with first term payment / (1 + rate) and
ratio 1 / (1 + rate): payment * (1 - (1 + rate)^-n) / rate. Let n -> infinity for the perpetuity: payment / rate.

Time O(1) (O(log n) for the power), space O(1).
"""


def geometric_sum(a: float, r: float, n: int) -> float:
    if r == 1:
        return float(a * n)
    return a * (1 - r ** n) / (1 - r)


def geometric_total(a: float, r: float) -> float:
    if abs(r) >= 1:
        return None
    return a / (1 - r)


def weighted_geometric(r: float) -> float:
    if abs(r) >= 1:
        return None
    return r / (1 - r) ** 2


def annuity_pv(payment: float, rate: float, n: int) -> float:
    if rate == 0:
        return float(payment * n)
    return payment * (1 - (1 + rate) ** -n) / rate


def perpetuity_pv(payment: float, rate: float) -> float:
    if rate <= 0:
        return None
    return payment / rate
