"""Power and sample size for a two-sided z-test.

Test H0: mu = 0 with n observations of known sd sigma: reject when |Z| >= z, Z = xbar sqrt(n) / sigma,
z = z_{1 - alpha/2}. If the true mean is delta, Z ~ N(d, 1) with d = delta sqrt(n) / sigma, so
    power(n) = P(Z >= z) + P(Z <= -z) = Phi(d - z) + Phi(-d - z).
Ignoring the far tail, power 1 - beta needs d >= z + z_{1-beta}, i.e. n = ((z_{1-alpha/2} + z_{1-beta}) sigma / delta)^2.
The exact smallest n includes the far tail: start from that formula (an upper bound, since the far tail only
adds power) and step down while the exact power still reaches the target. The power is increasing in n.

"Significance at the expected effect": the n at which d = z exactly (ceil((z sigma / delta)^2)) gives a test
statistic that lands above or below z with roughly equal probability: about 50% power, not 80%.

Two groups of n each: the difference of means has variance 2 sigma^2 / n, so d = delta sqrt(n / 2) / sigma.

Phi^-1 comes from statistics.NormalDist, applied to alpha / 2 (not 1 - alpha / 2, which cancels for tiny alpha);
tails use erfc. Time O(1) per power,
O(log n) for the sizes.
"""
import math
from statistics import NormalDist

_N = NormalDist()


def _phi_upper(x):        # P(Z > x)
    return 0.5 * math.erfc(x / math.sqrt(2))


def _crit(alpha):
    # -inv_cdf(alpha / 2), not inv_cdf(1 - alpha / 2): 1 - 5e-11 has already lost six digits of alpha / 2
    return -_N.inv_cdf(alpha / 2)


def _power_d(d, alpha):
    z = _crit(alpha)
    d = abs(d)
    return _phi_upper(z - d) + _phi_upper(z + d)


def power_two_sided(delta, sigma, n, alpha):
    return _power_d(delta * math.sqrt(n) / sigma, alpha)


def _smallest(power_of, alpha, target, ratio2):
    """smallest integer n >= 1 with power_of(n) >= target; ratio2 = (sigma / delta)^2 times the design factor."""
    za, zb = _crit(alpha), _N.inv_cdf(target)
    n = max(1, math.ceil((za + zb) ** 2 * ratio2))
    while power_of(n) < target:              # guard against rounding in the formula
        n += 1
    lo = 0                                     # power_of(lo) < target or lo = 0
    hi = n
    while hi - lo > 1:                         # exact power can reach the target earlier (far tail)
        mid = (lo + hi) // 2
        if power_of(mid) >= target:
            hi = mid
        else:
            lo = mid
    return hi


def sample_size(delta, sigma, alpha, power):
    return _smallest(lambda n: power_two_sided(delta, sigma, n, alpha), alpha, power, (sigma / delta) ** 2)


def significance_n(delta, sigma, alpha):
    z = _crit(alpha)
    n = max(1, math.ceil((z * sigma / delta) ** 2))
    return [n, power_two_sided(delta, sigma, n, alpha)]


def sample_size_two_groups(delta, sigma, alpha, power):
    return _smallest(lambda n: _power_d(delta * math.sqrt(n / 2) / sigma, alpha), alpha, power,
                     2 * (sigma / delta) ** 2)
