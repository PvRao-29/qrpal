"""Almgren-Chriss in discrete time: sell X shares over N periods, trading impact off against price risk.

Minimise  J(x) = sum_{k=1..N} [ eta (x_(k-1) - x_k)^2 + lam sigma^2 x_k^2 ],   x_0 = X, x_N = 0.

Setting dJ/dx_k = 0 for k = 1..N-1 gives a second-order linear difference equation

    x_(k+1) - 2 x_k + x_(k-1) = c x_k,      c = lam sigma^2 / eta.

Try x_k = r^k: r + 1/r = 2 + c, so r = e^(+/-kappa) with cosh(kappa) = 1 + c/2, i.e. 2 sinh(kappa/2) = sqrt(c).
Fitting x_0 = X and x_N = 0:

    x_k = X sinh(kappa (N - k)) / sinh(kappa N),      kappa = 2 asinh(sqrt(c) / 2).

c = 0 (no risk aversion or no volatility) is the straight line X (1 - k/N), which is TWAP.

sinh(kappa N) overflows a double once kappa N passes about 710, so the ratio is evaluated with decaying
exponentials only:  sinh(kappa (N-k)) / sinh(kappa N) = e^(-kappa k) (1 - e^(-2 kappa (N-k))) / (1 - e^(-2 kappa N)).

Costs: impact = eta sum n_k^2 with n_k = x_(k-1) - x_k; variance = sigma^2 sum x_k^2. For TWAP these are
eta X^2 / N and sigma^2 X^2 (N-1)(2N-1) / (6N).

Time O(N), space O(N).
"""
import math


def optimal_schedule(X, N, eta, sigma, lam):
    c = lam * sigma * sigma / eta
    if c == 0:
        return [X * (N - k) / N for k in range(N + 1)]
    kappa = 2 * math.asinh(math.sqrt(c) / 2)
    denom = math.expm1(-2 * kappa * N)
    return [X * (math.exp(-kappa * k) * (math.expm1(-2 * kappa * (N - k)) / denom)) for k in range(N + 1)]


def _cost(x, eta, sigma):
    impact = eta * sum((x[k - 1] - x[k]) ** 2 for k in range(1, len(x)))
    variance = sigma * sigma * sum(v * v for v in x[1:])
    return [impact, variance]


def schedule_cost(X, N, eta, sigma, lam):
    return _cost(optimal_schedule(X, N, eta, sigma, lam), eta, sigma)


def twap_cost(X, N, eta, sigma):
    return [eta * X * X / N, sigma * sigma * X * X * (N - 1) * (2 * N - 1) / (6 * N)]
