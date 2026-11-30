"""Independent oracle for brownian-exit.

The boundary-value problems (1/2) sigma^2 u'' + mu u' = 0 (exit side) and = -1 (exit time) have the textbook
solutions, which this oracle evaluates in their plainest form, with no expm1 and no small-drift series, in 70-digit
decimals. With 70 digits the cancellation that makes these forms useless in floating point is harmless (a drift of
1e-14 costs about 30 digits), so this checks the reference's numerical treatment directly:
    theta = 2 mu / sigma^2,  P(up) = (1 - e^{-theta b}) / (1 - e^{-theta (a + b)}),
    E[T] = (a P(up) - b (1 - P(up))) / mu,  and the driftless limits b / (a + b), a b / sigma^2 at mu = 0.
The running maximum: 2 P(Z > a / (sigma sqrt t)) with the normal tail integrated by Simpson's rule, not erfc.
"""
import math
from decimal import Decimal as D, localcontext


def _p_up(a, b, mu, sigma):
    a, b, mu, sigma = (D(repr(float(x))) for x in (a, b, mu, sigma))
    if mu == 0:
        return b / (a + b)
    th = 2 * mu / (sigma * sigma)
    return (1 - (-th * b).exp()) / (1 - (-th * (a + b)).exp())


def prob_hit_upper(a, b, mu, sigma):
    with localcontext() as c:
        c.prec = 70
        return float(_p_up(a, b, mu, sigma))


def expected_exit_time(a, b, mu, sigma):
    with localcontext() as c:
        c.prec = 70
        if mu == 0:
            A, B, S = D(repr(float(a))), D(repr(float(b))), D(repr(float(sigma)))
            return float(A * B / (S * S))
        p = _p_up(a, b, mu, sigma)
        A, B, M = D(repr(float(a))), D(repr(float(b))), D(repr(float(mu)))
        return float((A * p - B * (1 - p)) / M)


def _upper(z, steps=40000):
    a, b = z, z + 40.0
    h = (b - a) / steps
    f = lambda x: math.exp(-x * x / 2) / math.sqrt(2 * math.pi)
    s = f(a) + f(b) + 4 * math.fsum(f(a + (2 * i - 1) * h) for i in range(1, steps // 2 + 1)) \
        + 2 * math.fsum(f(a + 2 * i * h) for i in range(1, steps // 2))
    return s * h / 3


def prob_max_exceeds(a, t, sigma):
    return 2 * _upper(a / (sigma * math.sqrt(t)))
