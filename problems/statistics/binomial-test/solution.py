"""Exact two-sided binomial test, and its normal approximation.

Under H0 the count X is Binomial(n, p0) with pmf f(j) = C(n, j) p0^j (1 - p0)^(n - j). "At least as extreme
as the observation" is taken to mean "no more likely than the observation", so

    p_value = sum of f(j) over every j with f(j) <= f(k) * (1 + 1e-7).

The small relative slack makes outcomes that tie with k in exact arithmetic (for example k and n - k when
p0 = 0.5) count as ties in floating point too. When p0 = 0.5 this is 2 * P(X >= k) for k > n/2.

z-test: z = (k - n p0) / sqrt(n p0 (1 - p0)), p = 2 * (1 - Phi(|z|)) = erfc(|z| / sqrt(2)). No continuity
correction.

Numerics: the pmf is computed and compared in log space and the kept outcomes are added with log-sum-exp, so a
p-value that is representable as a double is never flushed to zero by an intermediate underflow.

Time O(n), space O(n).
"""
import math


def _log_pmf(n, j, p0):
    """log P(X = j) from lgamma, log and log1p. The direct product C(n, j) p0^j (1 - p0)^(n - j) can underflow in
    p0^j while the pmf itself is still a representable double (n = 500, j = 400, p0 = 0.1: the pmf is about
    1e-298, p0^j is 1e-400)."""
    return (math.lgamma(n + 1) - math.lgamma(j + 1) - math.lgamma(n - j + 1)
            + j * math.log(p0) + (n - j) * math.log1p(-p0))


def p_value(n, k, p0):
    logs = [_log_pmf(n, j, p0) for j in range(n + 1)]
    cut = logs[k] + math.log1p(1e-7)                    # the tie slack, compared in log space
    keep = [x for x in logs if x <= cut]
    m = max(keep)                                       # log-sum-exp of the outcomes at least as extreme
    return min(1.0, math.exp(m) * sum(math.exp(x - m) for x in keep))


def z_test_p_value(n, k, p0):
    z = (k - n * p0) / math.sqrt(n * p0 * (1.0 - p0))
    return math.erfc(abs(z) / math.sqrt(2.0))
