"""Shrinkage and the bias-variance trade-off.

Shrunk mean. c * xbar has mean c * mu and variance c^2 * sigma^2 / n, so

    MSE(c) = bias^2 + variance = (1 - c)^2 mu^2 + c^2 sigma^2 / n.

d/dc = -2 (1 - c) mu^2 + 2 c sigma^2 / n = 0   =>   c* = mu^2 / (mu^2 + sigma^2 / n).

Ridge with an orthonormal design. Each OLS coefficient is N(beta_j, sigma^2) and ridge divides it by 1 + lam:
bias -lam beta_j / (1 + lam), variance sigma^2 / (1 + lam)^2. Summing over the p coefficients,

    MSE(lam) = (lam^2 |beta|^2 + p sigma^2) / (1 + lam)^2,
    d/dlam   = 2 (lam |beta|^2 - p sigma^2) / (1 + lam)^3 = 0   =>   lam* = p sigma^2 / |beta|^2.

If beta = 0 the MSE p sigma^2 / (1 + lam)^2 falls for ever: no finite lam is best.

Time O(p), space O(1).
"""


def shrinkage_mse(mu: float, sigma: float, n: int, c: float) -> float:
    return (1.0 - c) ** 2 * mu * mu + c * c * sigma * sigma / n


def best_shrinkage(mu: float, sigma: float, n: int) -> float:
    return mu * mu / (mu * mu + sigma * sigma / n)


def ridge_mse_orthonormal(beta: list, sigma: float, lam: float) -> float:
    signal = sum(b * b for b in beta)
    return (lam * lam * signal + len(beta) * sigma * sigma) / (1.0 + lam) ** 2


def best_lambda(beta: list, sigma: float):
    signal = sum(b * b for b in beta)
    if signal == 0:
        return None
    return len(beta) * sigma * sigma / signal
