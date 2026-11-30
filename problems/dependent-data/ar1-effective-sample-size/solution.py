"""Effective sample size of the mean of a stationary AR(1).

x_t = mu + phi (x_{t-1} - mu) + eps_t, Var(eps) = sigma^2, |phi| < 1. Stationary variance g0 = sigma^2 / (1 - phi^2),
autocorrelations rho_k = phi^|k|.

Variance of the mean. Var(xbar) = (1/n^2) sum_{s,t} Cov(x_s, x_t) = (g0/n^2) sum_{s,t} phi^|s-t|. There are n - k
pairs at each lag k >= 1, on each side of the diagonal, so
    Var(xbar) = (g0/n) D,    D = 1 + 2 sum_{k=1}^{n-1} (1 - k/n) phi^k
              = (1 + phi)/(1 - phi) - 2 phi (1 - phi^n) / (n (1 - phi)^2).
n_eff = g0 / Var(xbar) = n / D is the number of independent draws with the same precision. As n -> inf,
n_eff / n -> (1 - phi)/(1 + phi).

The i.i.d. formula's own error. sum (x_t - xbar)^2 = sum (x_t - mu)^2 - n (xbar - mu)^2, so
E[s^2] = g0 (n - D)/(n - 1) and the ratio of the true variance of the mean to the one the i.i.d. formula reports
on average is D (n - 1)/(n - D); its square root is the factor by which naive t-statistics are too large.

Numerics.
- Near phi = 1 with n (1 - phi) small, the closed form subtracts two numbers of size 2/(1 - phi) to get one of size
  about n: it loses a factor (1 - phi) n of the digits. There n <= 2 / (1 - phi), so sum the lags directly in O(n).
- n - D vanishes as phi -> 1 (all observations nearly equal). It is (2/n) sum_k (n - k)(1 - phi^k), computed term
  by term with 1 - phi^k = -expm1(k log phi) in the same regime, so nothing cancels.
- 1 - phi^n uses expm1/log1p; near phi = -1 the closed form has two terms of the same sign, so it is stable.
Time O(1) for the closed form, O(n) with n <= 2/(1 - phi) in the near-unit-root branch. Space O(1).
"""
import math


def _one_minus_pow(phi, n):
    """1 - phi^n without cancellation."""
    if phi == 0:
        return 1.0
    lg = n * math.log1p(abs(phi) - 1.0)          # n log|phi|
    if phi > 0 or n % 2 == 0:
        return -math.expm1(lg)
    return 1.0 + math.exp(lg)


def _d(phi, n):
    """D = n Var(xbar) / g0."""
    if n == 1 or phi == 0:
        return 1.0
    e = 1.0 - phi
    if phi > 0 and n * e < 2:                       # near unit root: sum the lags (n <= 2/(1 - phi))
        acc, p = 0.0, 1.0
        for k in range(1, n):
            p *= phi
            acc += (n - k) * p
        return 1.0 + 2.0 * acc / n
    return (1.0 + phi) / e - 2.0 * phi * _one_minus_pow(phi, n) / (n * e * e)


def _n_minus_d(phi, n):
    if phi > 0 and n * (1.0 - phi) < 2:
        lp = math.log(phi)
        acc = 0.0
        for k in range(1, n):
            acc += (n - k) * -math.expm1(k * lp)
        return 2.0 * acc / n
    return n - _d(phi, n)


def mean_variance_ar1(phi, sigma, n):
    g0 = sigma * sigma / ((1.0 - phi) * (1.0 + phi))
    return g0 * _d(phi, n) / n


def effective_sample_size(phi, n):
    return n / _d(phi, n)


def ess_ratio_limit(phi):
    return (1.0 - phi) / (1.0 + phi)


def naive_se_ratio(phi, n):
    if n < 2:
        return None
    return math.sqrt(_d(phi, n) * (n - 1) / _n_minus_d(phi, n))
