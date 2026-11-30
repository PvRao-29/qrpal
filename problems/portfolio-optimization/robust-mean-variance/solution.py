"""Robust mean-variance with an ellipsoidal uncertainty set for the means.

Uncertainty set U = {mu : (mu - m)' T^-1 (mu - m) <= k^2} around the estimate m, with T (omega) positive
definite. Inner problem: min_{mu in U} mu'w = m'w - k sqrt(w'Tw) (Cauchy-Schwarz in the T^-1 metric; the
minimiser is mu* = m - k T w / sqrt(w'Tw)). Robust problem:

    max_w  m'w - k sqrt(w'Tw) - (g/2) w'Sw   [subject to 1'w = 1],

strictly concave for g > 0, S positive definite.

Budgeted. For w != 0 (always, since 1'w = 1) the objective is smooth: with s = sqrt(w'Tw),
m - k T w / s - g S w - l 1 = 0. For a fixed s this is linear in w: w(s) = A(s)^-1 (m - l 1), A(s) = g S + (k/s) T,
with l fixed by 1'w = 1. The true s is the root of phi(s) = sqrt(w(s)'T w(s)) - s. As s -> 0+, w(s) tends to
the minimum-T portfolio, so phi(0+) = 1/sqrt(1'T^-1 1) > 0; as s -> infinity, w(s) tends to the plain
mean-variance portfolio and phi -> -infinity. Any root gives a KKT point, which is unique by strict concavity,
so there is exactly one root: bracket it and bisect (in log s, to adjacent floating-point numbers).

Unbudgeted. w = 0 is optimal iff the subgradient condition m in k T^(1/2) B holds, i.e. m'T^-1 m <= k^2: the
estimate is not distinguishable from zero at confidence k. Otherwise w(s) = A(s)^-1 m and the same root search.
With T = S this is w = (1/g)(1 - k/theta)+ S^-1 m, theta = sqrt(m'S^-1 m): shrink the mean-variance position.

Each evaluation of phi is one O(n^3) solve; about 100-200 bisection steps.
"""
import math


def _solve(M, b):
    n = len(M)
    G = [list(M[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(G[r][c]))
        G[c], G[p] = G[p], G[c]
        for r in range(c + 1, n):
            f = G[r][c] / G[c][c]
            for k in range(c, n + 1):
                G[r][k] -= f * G[c][k]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (G[i][n] - sum(G[i][k] * x[k] for k in range(i + 1, n))) / G[i][i]
    return x


def _quad(w, M):
    n = len(w)
    return sum(w[i] * M[i][j] * w[j] for i in range(n) for j in range(n))


def worst_case_mean(weights, mu_hat, omega, kappa):
    return sum(a * b for a, b in zip(mu_hat, weights)) - kappa * math.sqrt(max(_quad(weights, omega), 0.0))


def _w_budget(mu, cov, omega, g, k, s):
    n = len(mu)
    A = [[g * cov[i][j] + (k / s) * omega[i][j] for j in range(n)] for i in range(n)]
    x, y = _solve(A, mu), _solve(A, [1.0] * n)
    lam = (sum(x) - 1) / sum(y)
    return [a - lam * b for a, b in zip(x, y)]


def _w_free(mu, cov, omega, g, k, s):
    n = len(mu)
    A = [[g * cov[i][j] + (k / s) * omega[i][j] for j in range(n)] for i in range(n)]
    return _solve(A, mu)


def _root(wfun, omega):
    phi = lambda s: math.sqrt(_quad(wfun(s), omega)) - s
    lo = 1.0
    while phi(lo) <= 0:
        lo /= 2
    hi = 1.0
    while phi(hi) > 0:
        hi *= 2
    for _ in range(400):                     # bisection in log s
        mid = math.sqrt(lo * hi)
        if mid <= lo or mid >= hi:
            break
        if phi(mid) > 0:
            lo = mid
        else:
            hi = mid
    return wfun(math.sqrt(lo * hi))


def robust_weights(mu_hat, cov, omega, gamma, kappa):
    n = len(mu_hat)
    if kappa == 0:
        A = [[gamma * v for v in row] for row in cov]
        x, y = _solve(A, mu_hat), _solve(A, [1.0] * n)
        lam = (sum(x) - 1) / sum(y)
        return [a - lam * b for a, b in zip(x, y)]
    return _root(lambda s: _w_budget(mu_hat, cov, omega, gamma, kappa, s), omega)


def robust_weights_unbudgeted(mu_hat, cov, omega, gamma, kappa):
    n = len(mu_hat)
    z = _solve(omega, mu_hat)
    if sum(a * b for a, b in zip(mu_hat, z)) <= kappa * kappa:
        return [0.0] * n
    if kappa == 0:
        return [v / gamma for v in _solve(cov, mu_hat)]
    return _root(lambda s: _w_free(mu_hat, cov, omega, gamma, kappa, s), omega)
