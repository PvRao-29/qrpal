"""Confidence interval for a mean, and two relatives.

mean_ci: by the CLT the sample mean is approximately N(mu, sigma^2 / n). Estimate sigma with the sample
standard deviation s (divide by n - 1) and report  xbar +/- z * s / sqrt(n).

flips_needed: under the fair-coin hypothesis the heads fraction after n flips has standard error
0.5 / sqrt(n). The coin's own expected fraction p sits z of those away from 0.5 once
|p - 0.5| >= z * 0.5 / sqrt(n), i.e. n >= (z / (2p - 1))^2. Take the ceiling.

two_sample_t (Welch): the two sample means are independent, so Var(abar - bbar) = va/na + vb/nb with each
variance estimated from its own sample. No pooling.

Time O(n), space O(1).
"""
import math


def _mean_var(xs):
    n = len(xs)
    m = sum(xs) / n
    return m, sum((x - m) ** 2 for x in xs) / (n - 1)


def mean_ci(xs, z):
    if len(xs) < 2:
        return None
    m, v = _mean_var(xs)
    half = z * math.sqrt(v / len(xs))
    return [m - half, m + half]


def flips_needed(p, z):
    bound = (z / (2.0 * p - 1.0)) ** 2
    return max(1, math.ceil(bound * (1.0 - 1e-9)))     # the guard only matters when the bound is a whole number


def two_sample_t(a, b):
    if len(a) < 2 or len(b) < 2:
        return None
    ma, va = _mean_var(a)
    mb, vb = _mean_var(b)
    se2 = va / len(a) + vb / len(b)
    if se2 == 0:
        return None
    return (ma - mb) / math.sqrt(se2)
