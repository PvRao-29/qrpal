"""Historical and normal value at risk (VaR) and conditional value at risk (CVaR, expected shortfall).

Losses are l_i = -r_i, sorted ascending l_(1) <= ... <= l_(n). With k = ceil(level * n):

    VaR  = l_(k)                         the smallest x with  #{l_i <= x} / n >= level,
                                         i.e. the loss exceeded with empirical probability at most 1 - level
    CVaR = mean of l_(k), ..., l_(n)     the VaR observation and the n - k larger ones

Normal returns N(mean, sd^2): the loss is N(-mean, sd^2), so with z = Phi^-1(level) and phi the standard pdf

    VaR  = z * sd - mean
    CVaR = E[loss | loss >= VaR] = sd * phi(z) / (1 - level) - mean        (integrate x phi(x) from z to infinity)

Time O(n log n) for the sort, space O(n).
"""
import math
from statistics import NormalDist


def _tail(returns, level):
    losses = sorted(-r for r in returns)
    n = len(losses)
    k = math.ceil(level * n - 1e-9)             # guards against level * n = 7.000000000000001
    k = min(max(k, 1), n)
    return losses[k - 1:]


def historical_var(returns, level):
    if not returns:
        return None
    return _tail(returns, level)[0]


def historical_cvar(returns, level):
    if not returns:
        return None
    tail = _tail(returns, level)
    return math.fsum(tail) / len(tail)


def normal_var(mean, sd, z):
    return z * sd - mean


def normal_cvar(mean, sd, level):
    z = NormalDist().inv_cdf(level)
    pdf = math.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)
    return sd * pdf / (1.0 - level) - mean
