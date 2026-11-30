"""Exact two-sided binomial test, and its normal approximation.

Under H0 the count X is Binomial(n, p0) with pmf f(j) = C(n, j) p0^j (1 - p0)^(n - j). "At least as extreme
as the observation" is taken to mean "no more likely than the observation", so

    p_value = sum of f(j) over every j with f(j) <= f(k) * (1 + 1e-7).

The small relative slack makes outcomes that tie with k in exact arithmetic (for example k and n - k when
p0 = 0.5) count as ties in floating point too. When p0 = 0.5 this is 2 * P(X >= k) for k > n/2.

z-test: z = (k - n p0) / sqrt(n p0 (1 - p0)), p = 2 * (1 - Phi(|z|)) = erfc(|z| / sqrt(2)). No continuity
correction.

Time O(n), space O(n).
"""
import math


def p_value(n, k, p0):
    pmf = [math.comb(n, j) * p0 ** j * (1.0 - p0) ** (n - j) for j in range(n + 1)]
    cut = pmf[k] * (1.0 + 1e-7)
    return min(1.0, sum(f for f in pmf if f <= cut))


def z_test_p_value(n, k, p0):
    z = (k - n * p0) / math.sqrt(n * p0 * (1.0 - p0))
    return math.erfc(abs(z) / math.sqrt(2.0))
