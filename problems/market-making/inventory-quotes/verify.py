"""Independent oracle for inventory-quotes, in 60-digit decimals.

- The second spread term (2 / gamma) ln(1 + gamma / k) with an ordinary 60-digit logarithm (no log1p): precise even
  at gamma = 1e-12; gamma = 0 is taken as the limit, evaluated at gamma = 1e-40.
- Best quote distances: maximise each profit rate numerically, by bisection on the sign of a central-difference
  slope (step 1e-30), no derivative formula.
"""
from decimal import Decimal as D, localcontext


def _d(x):
    return D(repr(float(x)))



def skew_to_flatten(q, gamma, sigma, time_left):
    with localcontext() as c:
        c.prec = 60
        return float(-_d(q) * _d(gamma) * _d(sigma) ** 2 * _d(time_left))


def reservation_price(mid, q, gamma, sigma, time_left):
    with localcontext() as c:
        c.prec = 60
        return float(_d(mid) - _d(q) * _d(gamma) * _d(sigma) ** 2 * _d(time_left))


def _spread(gamma, sigma, time_left, k):
    g = _d(gamma) if gamma != 0 else D("1e-40")
    return g * _d(sigma) ** 2 * _d(time_left) + 2 / g * (1 + g / _d(k)).ln()


def optimal_spread(gamma, sigma, time_left, k):
    with localcontext() as c:
        c.prec = 60
        return float(_spread(gamma, sigma, time_left, k))


def quotes(mid, q, gamma, sigma, time_left, k):
    with localcontext() as c:
        c.prec = 60
        r = _d(mid) - _d(q) * _d(gamma) * _d(sigma) ** 2 * _d(time_left)
        half = _spread(gamma, sigma, time_left, k) / 2
        return [float(r - half), float(r + half)]


def _argmax(f):
    h = D("1e-30")
    up = lambda x: f(x + h) > f(x - h)
    lo, hi = D("1e-20"), D(1)
    while up(hi):
        hi *= 2
    for _ in range(220):
        mid = (lo + hi) / 2
        if up(mid):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def best_distance_exponential(k):
    with localcontext() as c:
        c.prec = 60
        K = _d(k)
        return float(_argmax(lambda x: x * (-K * x).exp()))


def best_distance_power(delta0, beta):
    with localcontext() as c:
        c.prec = 60
        d0, b = _d(delta0), _d(beta)
        return float(_argmax(lambda x: x * ((1 + x / d0).ln() * -b).exp()))
