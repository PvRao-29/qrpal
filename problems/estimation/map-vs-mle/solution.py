"""MAP estimates of a normal mean, and how they trade bias for variance.

Data x_1..x_n ~ N(mu, sigma2) with sigma2 known; prior mu ~ N(m0, tau2). The log posterior is, up to a constant,
    -sum (x_i - mu)^2 / (2 sigma2) - (mu - m0)^2 / (2 tau2),
a concave quadratic in mu. Setting its derivative n (xbar - mu) / sigma2 - (mu - m0) / tau2 to zero gives the
precision-weighted average
    MAP = w xbar + (1 - w) m0,   w = n tau2 / (n tau2 + sigma2) = (n / sigma2) / (n / sigma2 + 1 / tau2).
The MLE is xbar, the limit tau2 -> infinity (or n -> infinity).

Risk at a true mean mu: xbar ~ N(mu, sigma2 / n), so MAP - mu = w (xbar - mu) + (1 - w)(m0 - mu):
    bias = (1 - w)(m0 - mu),  variance = w^2 sigma2 / n,  mse = bias^2 + variance.

Laplace prior, density exp(-|mu - m0| / b) / (2b): the log posterior has a kink at m0 and its subgradient is
n (xbar - mu) / sigma2 - sign(mu - m0) / b. Zero is reached at the soft threshold
    MAP = m0 + sign(d) max(|d| - lam, 0),   d = xbar - m0,   lam = sigma2 / (n b).
This is the lasso in one dimension.

The weights are written with 1 - w = sigma2 / (n tau2 + sigma2) directly, not as 1 - w, so that a very weak or very
strong prior loses no digits. Time O(n), space O(1).
"""
import math


def map_normal(xs, sigma2, m0, tau2):
    n = len(xs)
    if n == 0:
        return float(m0)
    xbar = math.fsum(xs) / n
    den = n * tau2 + sigma2
    return (n * tau2 / den) * xbar + (sigma2 / den) * m0


def map_risk(mu, n, sigma2, m0, tau2):
    den = n * tau2 + sigma2
    w, one_minus_w = n * tau2 / den, sigma2 / den
    bias = one_minus_w * (m0 - mu)
    var = w * w * sigma2 / n
    return [bias, var, bias * bias + var]


def map_laplace(xs, sigma2, m0, b):
    n = len(xs)
    if n == 0:
        return float(m0)
    d = math.fsum(x - m0 for x in xs) / n
    lam = sigma2 / (n * b)
    if abs(d) <= lam:
        return float(m0)
    return m0 + math.copysign(abs(d) - lam, d)
