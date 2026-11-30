"""Independent oracle for ar1-moments: from the process itself, not the closed forms (60-digit decimals).

- stationary moments from the MA(infinity) form y_t = c sum_k phi^k + sum_k phi^k e_{t-k}: the mean is c sum phi^k,
  the variance sigma^2 sum phi^(2k), the lag-h autocovariance sigma^2 sum phi^k phi^(k+h); series summed until the
  terms are below 1e-50 (covers |phi| <= 0.9995);
- half life: bisection for t with phi^t = 1/2;
- forecast: iterate E[y_{t+1}] = c + phi E[y_t] h times (covers h <= 200000).
"""
from decimal import Decimal as D, localcontext


def _d(x):
    return D(repr(float(x)))


def _sum(r, scale=D(1)):
    total, term = D(0), scale
    while abs(term) > D("1e-50"):
        total += term
        term *= r
    return total


def ar1_mean(c, phi):
    if abs(phi) >= 1:
        return None
    with localcontext() as ctx:
        ctx.prec = 60
        return float(_sum(_d(phi), _d(c)))


def ar1_variance(phi, sigma):
    if abs(phi) >= 1:
        return None
    with localcontext() as ctx:
        ctx.prec = 60
        p = _d(phi)
        return float(_d(sigma) ** 2 * _sum(p * p))


def ar1_autocorr(phi, h):
    if abs(phi) >= 1:
        return None
    with localcontext() as ctx:
        ctx.prec = 60
        p = _d(phi)
        return float(_sum(p * p, p ** h) / _sum(p * p))


def half_life(phi):
    if not 0 < phi < 1:
        return None
    with localcontext() as ctx:
        ctx.prec = 60
        p, lo, hi = _d(phi), D(0), D(1)
        while p ** hi > D("0.5"):
            hi *= 2
        for _ in range(220):
            mid = (lo + hi) / 2
            if (mid * p.ln()).exp() > D("0.5"):
                lo = mid
            else:
                hi = mid
        return float((lo + hi) / 2)


def forecast(c, phi, y_now, h):
    with localcontext() as ctx:
        ctx.prec = 60
        y, cc, p = _d(y_now), _d(c), _d(phi)
        for _ in range(h):
            y = cc + p * y
        return float(y)


def covers(t):
    name, args = t["call"], t["args"]
    if name in ("ar1_mean", "ar1_variance", "ar1_autocorr"):
        phi = args[1] if name == "ar1_mean" else args[0]
        return abs(phi) >= 1 or abs(phi) <= 0.9995
    if name == "forecast":
        return args[3] <= 200000
    return True
