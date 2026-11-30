"""Independent oracle for value-at-risk.

- historical: losses sorted exactly; k = ceil(level * n) computed exactly with level read as the decimal it is
  written as (so 0.07 * 100 is exactly 7); CVaR is the exact mean of the positions k..n;
- normal_var: z sd - mean, exactly;
- normal_cvar: the quantile by bisection on Phi built from math.erfc (not NormalDist), then the tail mean of the loss
  as an integral, -mean + sd * (integral_z^inf x phi(x) dx) / (1 - level), by Simpson's rule (not the pdf formula).
"""
import math
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _tail(returns, level):
    losses = sorted(-_q(r) for r in returns)
    n = len(losses)
    k = math.ceil(_q(level) * n)
    k = min(max(k, 1), n)
    return losses[k - 1:]


def historical_var(returns, level):
    return None if not returns else float(_tail(returns, level)[0])


def historical_cvar(returns, level):
    if not returns:
        return None
    t = _tail(returns, level)
    return float(sum(t) / len(t))


def normal_var(mean, sd, z):
    return float(_q(z) * _q(sd) - _q(mean))


def normal_cvar(mean, sd, level):
    phi_cdf = lambda x: 0.5 * math.erfc(-x / math.sqrt(2))
    lo, hi = -40.0, 40.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if phi_cdf(mid) < level:
            lo = mid
        else:
            hi = mid
    z = (lo + hi) / 2
    f = lambda x: x * math.exp(-x * x / 2) / math.sqrt(2 * math.pi)
    a, b, steps = z, z + 40.0, 40000
    h = (b - a) / steps
    s = f(a) + f(b) + 4 * math.fsum(f(a + (2 * i - 1) * h) for i in range(1, steps // 2 + 1)) \
        + 2 * math.fsum(f(a + 2 * i * h) for i in range(1, steps // 2))
    return -mean + sd * (s * h / 3) / (1 - level)
