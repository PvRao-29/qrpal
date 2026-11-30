"""Independent oracle for ewma-volatility: unrolled sums instead of recursions.

- sigma2_t = beta^t init + sum_{k<t} beta^(t-1-k) (omega + alpha r_k^2), computed from scratch for every t in exact
  fractions (EWMA is omega = 0, alpha = 1 - lam, beta = lam); covers up to 600 returns;
- long-run variance: the series omega sum_k (alpha + beta)^k summed in 50-digit decimals (alpha + beta <= 0.999);
- h-step forecast: omega sum_{j<h-1} (alpha + beta)^j + (alpha + beta)^(h-1) sigma2_next, exactly.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _path(returns, omega, alpha, beta, init, upto):
    w, a, b, s0 = F(omega), F(alpha), F(beta), F(init)
    R = [F(r) for r in returns]
    out = []
    for t in range(upto + 1):
        out.append(b ** t * s0 + sum(b ** (t - 1 - k) * (w + a * R[k] * R[k]) for k in range(t)))
    return out


def ewma_variance(returns, lam, init):
    return [float(v) for v in _path(returns, 0, 1 - F(lam), lam, init, len(returns))[:len(returns)]]


def ewma_vol_forecast(returns, lam, init, periods_per_year):
    s = _path(returns, 0, 1 - F(lam), lam, init, len(returns))[-1] * F(periods_per_year)
    with localcontext() as c:
        c.prec = 40
        return float(D(s.numerator).sqrt() / D(s.denominator).sqrt())


def garch_variance(returns, omega, alpha, beta, init):
    return [float(v) for v in _path(returns, omega, alpha, beta, init, len(returns))[:len(returns)]]


def garch_long_run(omega, alpha, beta):
    if alpha + beta >= 1:
        return None
    with localcontext() as c:
        c.prec = 50
        p, w = D(repr(float(alpha))) + D(repr(float(beta))), D(repr(float(omega)))
        total, term = D(0), w
        while term > D("1e-52") * max(total, D(1)):
            total += term
            term *= p
        return float(total)


def garch_forecast(omega, alpha, beta, sigma2_next, h):
    w, p = F(omega), F(alpha) + F(beta)
    return float(w * sum(p ** j for j in range(h - 1)) + p ** (h - 1) * F(sigma2_next))


def covers(t):
    if t["call"] in ("ewma_variance", "ewma_vol_forecast", "garch_variance"):
        return len(t["args"][0]) <= 600
    if t["call"] == "garch_long_run":
        return t["args"][1] + t["args"][2] >= 1 or t["args"][1] + t["args"][2] <= 0.999
    return True
