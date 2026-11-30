"""Annualised volatility and the volatility drag.

annual_vol: sample variance s^2 = sum (r - mean)^2 / (n - 1); i.i.d. returns have variances that add across
periods, so a year's sd is s * sqrt(P).

up_down_net: (1 + x)(1 - x) - 1 = -x^2. Any wobble around a level loses money when compounded.

geometric_mean_return: g = (prod (1 + r_t))^(1 / n) - 1 = exp(mean of log(1 + r_t)) - 1.

drag_estimate: log(1 + r) ~ r - r^2 / 2, so the mean log return is about mean - (sd^2 + mean^2) / 2, and
exponentiating puts the mean^2 / 2 back: g ~ mean - sd^2 / 2.

Time O(n), space O(1).
"""
import math


def annual_vol(returns, periods_per_year):
    n = len(returns)
    if n < 2:
        return None
    mean = math.fsum(returns) / n
    var = math.fsum((r - mean) ** 2 for r in returns) / (n - 1)
    return math.sqrt(var) * math.sqrt(periods_per_year)


def up_down_net(x):
    # (1 + x)(1 - x) - 1 = -x^2. Written as the product it cancels for small x (x = 1e-6 keeps only ~4 digits).
    return -x * x


def geometric_mean_return(returns):
    n = len(returns)
    if n == 0 or min(returns) <= -1:
        return None
    return math.exp(math.fsum(math.log1p(r) for r in returns) / n) - 1.0


def drag_estimate(mean, sd):
    return mean - 0.5 * sd * sd
