"""How large must a sample correlation be before it means anything?

Fisher's transformation: for n pairs from a bivariate normal with true correlation rho,
atanh(r) is approximately N(atanh(rho), 1 / (n - 3)). Under rho = 0 the statistic atanh(r) * sqrt(n - 3)
is approximately standard normal, so |r| is significant at z standard errors when

    |atanh(r)| >= z / sqrt(n - 3)    <=>    |r| >= tanh(z / sqrt(n - 3)).

Solving the same inequality for n:  n >= 3 + (z / atanh|r|)^2, and n must be at least 4 for the
approximation to exist.

The t-statistic r sqrt(n - 2) / sqrt(1 - r^2) is the exact-under-normality alternative (Student t with
n - 2 degrees of freedom) and equals the t-statistic of the slope when one variable is regressed on the other.

Time O(1), space O(1).
"""
import math


def min_significant_corr(n, z):
    return math.tanh(z / math.sqrt(n - 3))


def sample_size_for_corr(r, z):
    bound = 3.0 + (z / math.atanh(abs(r))) ** 2
    return max(4, math.ceil(bound * (1.0 - 1e-9)))


def corr_t_stat(r, n):
    return r * math.sqrt(n - 2) / math.sqrt(1.0 - r * r)
