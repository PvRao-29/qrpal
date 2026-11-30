"""Minimum-variance, efficient-frontier and tangency portfolios from linear solves.

Minimum variance. Minimise w' S w subject to 1' w = 1. The Lagrangian w' S w - 2 k (1' w - 1) has gradient
2 S w - 2 k 1, so S w = k 1: every asset has the same covariance with the portfolio. Hence w = k S^-1 1, and the
budget constraint fixes k:

    w = y / (1' y),        where S y = 1.

Target return. Add the constraint mu' w = r, with a second multiplier: S w = k 1 + g mu, so
w = k y + g z with S y = 1 and S z = mu. Plugging into the two constraints gives a 2 x 2 system in the scalars
a = 1' y, b = 1' z (= mu' y), c = mu' z:

    [a  b] [k]   [1]            k = (c - b r) / (a c - b^2)
    [b  c] [g] = [r]     =>     g = (a r - b) / (a c - b^2)

a c - b^2 > 0 by Cauchy-Schwarz unless mu is a multiple of 1, in which case the return constraint is either
redundant or impossible.

Tangency. Maximising mu' w / sqrt(w' S w) (which does not depend on the scale of w) gives S w proportional to mu:
w = z / (1' z), undefined when 1' z = 0.

S is positive definite, so S y = 1 and S z = mu are solved with one Cholesky factorisation S = L L' followed by a
forward and a backward substitution per right-hand side. No inverse is formed. A failed pivot means S is not
positive definite.

Time O(n^3), space O(n^2).
"""
import math

EPS = 1e-9


def _cholesky(A):
    n = len(A)
    L = [[0.0] * n for _ in range(n)]
    for j in range(n):
        d = A[j][j] - sum(L[j][k] ** 2 for k in range(j))
        if d < EPS:
            return None
        L[j][j] = math.sqrt(d)
        for i in range(j + 1, n):
            L[i][j] = (A[i][j] - sum(L[i][k] * L[j][k] for k in range(j))) / L[j][j]
    return L


def _solve(L, b):
    """Solve L L' x = b: forward substitution, then backward."""
    n = len(b)
    y = [0.0] * n
    for i in range(n):
        y[i] = (b[i] - sum(L[i][k] * y[k] for k in range(i))) / L[i][i]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - sum(L[k][i] * x[k] for k in range(i + 1, n))) / L[i][i]
    return x


def min_variance_weights(cov):
    L = _cholesky(cov)
    if L is None:
        return None
    y = _solve(L, [1.0] * len(cov))
    total = sum(y)
    return [v / total for v in y]


def efficient_weights(cov, mu, target):
    L = _cholesky(cov)
    if L is None or max(mu) - min(mu) < 1e-12:
        return None
    y = _solve(L, [1.0] * len(cov))
    z = _solve(L, mu)
    a, b, c = sum(y), sum(z), sum(m * v for m, v in zip(mu, z))
    det = a * c - b * b
    k = (c - b * target) / det
    g = (a * target - b) / det
    return [k * yi + g * zi for yi, zi in zip(y, z)]


def tangency_weights(cov, mu):
    L = _cholesky(cov)
    if L is None:
        return None
    z = _solve(L, mu)
    total = sum(z)
    if abs(total) < EPS:
        return None
    return [v / total for v in z]
