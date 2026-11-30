"""Describe a sample: variance, standard error, z-scores, and how variances combine.

sample_variance: s^2 = sum (x - xbar)^2 / (n - 1). The deviations are taken from the sample mean, which was
fitted to the same data, so their sum of squares has expectation (n - 1) sigma^2, not n sigma^2.

standard_error: Var(xbar) = sigma^2 / n for independent draws, so se = s / sqrt(n).

z_scores: (x - xbar) / s.

var_of_linear: Var(aX + bY) = Cov(aX + bY, aX + bY) = a^2 Var X + b^2 Var Y + 2ab Cov(X, Y).

var_of_mean: the sum of n terms has n variances sigma^2 and n(n - 1) covariances rho sigma^2. Dividing by
n^2: sigma^2 (1 + (n - 1) rho) / n = sigma^2 [(1 - rho) / n + rho], which never drops below rho sigma^2.

Time O(n), space O(n) for the z-scores and O(1) otherwise.
"""
import math


def sample_variance(xs):
    n = len(xs)
    if n < 2:
        return None
    m = sum(xs) / n
    return sum((x - m) ** 2 for x in xs) / (n - 1)


def standard_error(xs):
    v = sample_variance(xs)
    if v is None:
        return None
    return math.sqrt(v / len(xs))


def z_scores(xs):
    v = sample_variance(xs)
    if v is None or v == 0:
        return None
    m = sum(xs) / len(xs)
    s = math.sqrt(v)
    return [(x - m) / s for x in xs]


def var_of_linear(var_x, var_y, cov, a, b):
    return a * a * var_x + b * b * var_y + 2.0 * a * b * cov


def var_of_mean(sigma, n, rho):
    return sigma * sigma * (1.0 + (n - 1) * rho) / n
