"""Independent oracle for multiple-testing.

- prob_any_false_positive: 1 - (1 - alpha)^n in exact fractions;
- expected_max_normal: the tail form E[M] = integral_0^inf (1 - Phi^n) dx - integral_-inf^0 Phi^n dx (the reference
  integrates x n phi Phi^(n-1)), each piece by composite Simpson on a fine grid, Phi from math.erfc, with
  1 - Phi^n computed as -expm1(n log Phi) so the upper tail keeps its digits;
- lucky_sharpe and trials_to_fake from that, the latter by doubling and bisection over n.
"""
import math
from fractions import Fraction as F


def prob_any_false_positive(n_tests, alpha):
    return float(1 - (1 - F(alpha)) ** n_tests)


def _simpson(f, a, b, steps):
    h = (b - a) / steps
    s = f(a) + f(b) + 4 * math.fsum(f(a + (2 * i - 1) * h) for i in range(1, steps // 2 + 1)) \
        + 2 * math.fsum(f(a + 2 * i * h) for i in range(1, steps // 2))
    return s * h / 3


def _logphi(x):
    return math.log(0.5 * math.erfc(-x / math.sqrt(2)))


def expected_max_normal(n):
    if n == 1:
        return 0.0
    upper = _simpson(lambda x: -math.expm1(n * _logphi(x)), 0.0, 12.0, 24000)
    lower = _simpson(lambda x: math.exp(n * _logphi(x)), -12.0, 0.0, 24000)
    return upper - lower


def lucky_sharpe(n_trials, years):
    return expected_max_normal(n_trials) / math.sqrt(years)


def trials_to_fake(sharpe, years):
    """Doubling, then bisection over n (the expected maximum increases with n), with the oracle's own integral."""
    target = sharpe * math.sqrt(years)
    if target <= 0:
        return 1
    hi = 1
    while expected_max_normal(hi) < target:
        hi *= 2
    lo = hi // 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if expected_max_normal(mid) >= target:
            hi = mid
        else:
            lo = mid
    return hi


TOLERANCE = {"rtol": 1e-7, "atol": 1e-12}
