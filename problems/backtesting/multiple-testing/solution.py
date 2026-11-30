"""Selection bias: the best of N backtests.

P(at least one false positive in n independent tests at level alpha) = 1 - (1 - alpha)^n.

The maximum M of n i.i.d. standard normals has CDF Phi(x)^n and density n phi(x) Phi(x)^(n-1), so

    E[M] = integral over the real line of  x * n * phi(x) * Phi(x)^(n-1)  dx.

There is no closed form beyond n = 5, so integrate numerically. The integrand is smooth and vanishes (with all its
derivatives) far faster than any power at both ends, and for such functions the plain trapezoid rule converges
faster than any power of the step. A step of 1/256 on [-10, 10] is far beyond the 1e-7 that is asked for, for any
n up to at least 10^5.

Under the null, an annualised Sharpe estimated from Y years is about N(0, 1/Y), so the best of N has expected
Sharpe E[M_N] / sqrt(Y). E[M_N] increases with N, so the smallest N reaching a target is found by doubling and
then bisecting.

Time O(grid) per expectation (about 5,000 function evaluations) and O(grid * log N) for trials_to_fake.
"""
import math

_SQRT2 = math.sqrt(2.0)
_SQRT2PI = math.sqrt(2.0 * math.pi)
_H = 1.0 / 256.0
_L = 10.0


def prob_any_false_positive(n_tests, alpha):
    # 1 - (1 - alpha)^n via expm1 / log1p: written directly it cancels for a tiny alpha (a Bonferroni level, 1e-10)
    if alpha >= 1.0:
        return 1.0
    return -math.expm1(n_tests * math.log1p(-alpha))


def expected_max_normal(n):
    steps = int(round(2 * _L / _H))
    total = 0.0
    for k in range(steps + 1):          # the end points contribute nothing measurable, so no half weights needed
        x = -_L + k * _H
        cdf = 0.5 * math.erfc(-x / _SQRT2)
        pdf = math.exp(-0.5 * x * x) / _SQRT2PI
        total += x * n * pdf * cdf ** (n - 1)
    return total * _H


def lucky_sharpe(n_trials, years):
    return expected_max_normal(n_trials) / math.sqrt(years)


def trials_to_fake(sharpe, years):
    target = sharpe * math.sqrt(years)
    if target <= 0:
        return 1                        # E[max of 1] = 0 already reaches it
    hi = 2
    while expected_max_normal(hi) < target:
        hi *= 2
    lo = hi // 2                        # expected_max_normal(lo) < target <= expected_max_normal(hi)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if expected_max_normal(mid) < target:
            lo = mid
        else:
            hi = mid
    return hi
