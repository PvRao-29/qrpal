"""Growth-optimal (Kelly) portfolios of several assets, fractional Kelly, and the chance of a drawdown.

Model: dS_i / S_i = mu_i dt + dB_i with Cov(dB) = S dt; cash earns rf. Holding fractions w of wealth (rest in
cash, rebalanced continuously): dW / W = (rf + w'e) dt + w'dB, e = mu - rf 1. By Ito,
d log W = (rf + w'e - w'Sw / 2) dt + w'dB, so the growth rate is g(w) = rf + w'e - w'Sw/2.
Maximise: e = S w, so w* = S^-1 e and g* = rf + H/2 with H = e'S^-1 e (the squared maximum Sharpe ratio).
Fraction f of Kelly: g(f w*) = rf + (f - f^2/2) H; zero excess growth at f = 2, half of it at f = 1 - 1/sqrt 2.

Drawdown: log W_t - log W_0 is a Brownian motion with drift m = rf + (f - f^2/2) H and variance rate
s2 = f^2 H. For m > 0, P(ever down by a factor L) = exp(-2 m (-log L) / s2) = L^(2 m / s2); with rf = 0 this is
L^(2/f - 1), independent of the assets. If m <= 0 (and s2 > 0) the walk hits every level: probability 1. With no
risk (s2 = 0) wealth grows at rf deterministically: probability 1 if rf < 0, else 0.

Time O(n^3) (one Cholesky solve), space O(n^2).
"""
import math


def _cholesky(S):
    n = len(S)
    top = max(S[i][i] for i in range(n))
    if top <= 0:
        return None
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = S[i][j] - sum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                if s <= 1e-10 * top:
                    return None
                L[i][i] = math.sqrt(s)
            else:
                L[i][j] = s / L[j][j]
    return L


def _solve(L, b):
    n = len(L)
    y = [0.0] * n
    for i in range(n):
        y[i] = (b[i] - sum(L[i][k] * y[k] for k in range(i))) / L[i][i]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - sum(L[k][i] * x[k] for k in range(i + 1, n))) / L[i][i]
    return x


def _kelly(mu, cov, rf):
    L = _cholesky(cov)
    if L is None:
        return None
    e = [m - rf for m in mu]
    w = _solve(L, e)
    return w, sum(a * b for a, b in zip(e, w))


def kelly_weights(mu, cov, rf):
    k = _kelly(mu, cov, rf)
    return None if k is None else k[0]


def growth_rate(weights, mu, cov, rf):
    n = len(weights)
    var = sum(weights[i] * cov[i][j] * weights[j] for i in range(n) for j in range(n))
    return rf + sum(w * (m - rf) for w, m in zip(weights, mu)) - var / 2


def fractional_kelly_growth(mu, cov, rf, fraction):
    k = _kelly(mu, cov, rf)
    if k is None:
        return None
    return rf + (fraction - fraction * fraction / 2) * k[1]


def drawdown_probability(mu, cov, rf, fraction, level):
    k = _kelly(mu, cov, rf)
    if k is None:
        return None
    H = k[1]
    s2 = fraction * fraction * H
    m = rf + (fraction - fraction * fraction / 2) * H
    if fraction == 0 or all(abs(x - rf) <= 1e-12 for x in mu):      # no risky position: deterministic growth at rf
        return 1.0 if rf < 0 else 0.0
    if m <= 0:
        return 1.0
    return math.exp(2 * m / s2 * math.log(level))
