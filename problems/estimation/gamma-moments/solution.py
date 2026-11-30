"""Method of moments for a gamma and a beta distribution.

Gamma(shape k, scale theta) has mean k theta and variance k theta^2. Setting them equal to the sample mean m and the
sample variance v (dividing by n) and solving:
    theta = v / m,   k = m / theta = m^2 / v.
Beta(a, b) has mean a / (a + b) and variance m (1 - m) / (a + b + 1). With s = a + b:
    s = m (1 - m) / v - 1,   a = m s,   b = (1 - m) s,
which is a valid beta only when s > 0, i.e. v < m (1 - m).

Numerics: v is computed in two passes (deviations from the mean, with the usual correction term), never as
mean(x^2) - m^2, which loses every digit when the mean is large compared with the spread.

Time O(n), space O(n).
"""
import math


def _mean_var(xs):
    n = len(xs)
    m = math.fsum(xs) / n
    d = [x - m for x in xs]
    # corrected two-pass: the second term removes the rounding error left in m
    v = (math.fsum(t * t for t in d) - math.fsum(d) ** 2 / n) / n
    return m, v


def gamma_moments(xs):
    if len(xs) < 2 or min(xs) == max(xs):
        return None
    m, v = _mean_var(xs)
    return [m * m / v, v / m]


def beta_moments(xs):
    if len(xs) < 2 or min(xs) == max(xs):
        return None
    m, v = _mean_var(xs)
    s = m * (1 - m) / v - 1
    if s <= 0:
        return None
    return [m * s, (1 - m) * s]
