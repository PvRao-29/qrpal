"""EWMA (RiskMetrics) and GARCH(1,1) variance forecasts.

Alignment: sigma2[t] forecasts Var(r_t) and uses r_0..r_{t-1} only, so r_{t-1} enters at t.

    EWMA   sigma2[0] = init,  sigma2[t] = lam * sigma2[t-1] + (1 - lam) * r_{t-1}^2
    GARCH  sigma2[0] = init,  sigma2[t] = omega + alpha * r_{t-1}^2 + beta * sigma2[t-1]

Unrolled, the EWMA is lam^t * init + (1 - lam) * sum_k lam^k r_{t-1-k}^2: geometric weights on past squares.
It is GARCH with omega = 0, alpha = 1 - lam, beta = lam.

Annualised next-period vol: sqrt(periods_per_year * sigma2[n]), with sigma2[n] one step past the data.

GARCH forecasts. With r_t = sigma_t z_t, E_t[r_{t+j}^2] = E_t[sigma2_{t+j}], so taking E_t of the recursion,

    E_t[sigma2_{t+j+1}] = omega + (alpha + beta) * E_t[sigma2_{t+j}]

an AR(1) in the expected variance with persistence p = alpha + beta. Its fixed point is the long-run variance
V = omega / (1 - p) (only when p < 1), and

    E_t[sigma2_{t+h}] = V + p^(h-1) * (sigma2_{t+1} - V)          (p < 1)
                      = sigma2_{t+1} + (h - 1) * omega              (p = 1)

The reference iterates the one-step recursion h - 1 times, which covers every p with no cancellation near p = 1.

Time O(n) for the series, O(h) for the forecast; O(1) extra space.
"""
import math


def _recursion(returns, omega, alpha, beta, init, steps):
    s, out = float(init), []
    for t in range(steps):
        out.append(s)
        if t < len(returns):
            s = omega + alpha * returns[t] ** 2 + beta * s
    return out, s


def ewma_variance(returns, lam, init):
    return _recursion(returns, 0.0, 1 - lam, lam, init, len(returns))[0]


def ewma_vol_forecast(returns, lam, init, periods_per_year):
    s = _recursion(returns, 0.0, 1 - lam, lam, init, len(returns))[1]
    return math.sqrt(periods_per_year * s)


def garch_variance(returns, omega, alpha, beta, init):
    return _recursion(returns, omega, alpha, beta, init, len(returns))[0]


def garch_long_run(omega, alpha, beta):
    if alpha + beta >= 1:
        return None
    return omega / (1 - alpha - beta)


def garch_forecast(omega, alpha, beta, sigma2_next, h):
    s = float(sigma2_next)
    for _ in range(h - 1):
        s = omega + (alpha + beta) * s
    return s
