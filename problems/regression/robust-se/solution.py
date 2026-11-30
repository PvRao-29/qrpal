"""Heteroskedasticity-robust (White, HC0) and Newey-West standard errors.

With A = [1 | X], beta = (A'A)^-1 A'y = beta_true + (A'A)^-1 A'eps, so for ANY error covariance Omega

    Var(beta) = (A'A)^-1  A' Omega A  (A'A)^-1            ("bread, meat, bread")

The classical formula sigma^2 (A'A)^-1 is the special case Omega = sigma^2 I. Otherwise the meat has to be
estimated from the residuals e_t and the rows a_t of A:

    HC0:         S = sum_t e_t^2 a_t a_t'
    Newey-West:  S = sum_t e_t^2 a_t a_t' + sum_{l=1..L} w_l sum_{t>l} e_t e_{t-l} (a_t a_{t-l}' + a_{t-l} a_t'),
                 w_l = 1 - l / (L + 1)     (Bartlett weights: they keep S positive semidefinite)

    se_j = sqrt( [ (A'A)^-1 S (A'A)^-1 ]_jj ),   no small-sample correction.

Time O(n p^2 (L + 1) + p^3), space O(n p).
"""
import math


def _inverse(M):
    """Inverse by Gauss-Jordan with partial pivoting (M is a well-conditioned Gram matrix here)."""
    p = len(M)
    aug = [list(map(float, row)) + [1.0 if i == j else 0.0 for j in range(p)] for i, row in enumerate(M)]
    for c in range(p):
        piv = max(range(c, p), key=lambda r: abs(aug[r][c]))
        aug[c], aug[piv] = aug[piv], aug[c]
        d = aug[c][c]
        aug[c] = [v / d for v in aug[c]]
        for r in range(p):
            if r != c and aug[r][c] != 0.0:
                f = aug[r][c]
                aug[r] = [a - f * b for a, b in zip(aug[r], aug[c])]
    return [row[p:] for row in aug]


def _sandwich_se(X, y, lags):
    n = len(y)
    A = [[1.0] + [float(v) for v in row] for row in X]
    p = len(A[0])
    bread = _inverse([[sum(r[a] * r[b] for r in A) for b in range(p)] for a in range(p)])
    moment = [sum(r[a] * v for r, v in zip(A, y)) for a in range(p)]
    beta = [sum(bread[a][b] * moment[b] for b in range(p)) for a in range(p)]
    # score vectors g_t = e_t * a_t ; the meat is a weighted sum of their outer products
    g = []
    for r, v in zip(A, y):
        e = v - sum(c * b for c, b in zip(r, beta))
        g.append([e * c for c in r])
    meat = [[sum(gt[a] * gt[b] for gt in g) for b in range(p)] for a in range(p)]
    for lag in range(1, lags + 1):
        w = 1.0 - lag / (lags + 1.0)
        for a in range(p):
            for b in range(p):
                gamma_ab = sum(g[t][a] * g[t - lag][b] for t in range(lag, n))
                meat[a][b] += w * gamma_ab
                meat[b][a] += w * gamma_ab
    half = [[sum(bread[a][c] * meat[c][b] for c in range(p)) for b in range(p)] for a in range(p)]
    return [math.sqrt(max(0.0, sum(half[j][c] * bread[c][j] for c in range(p)))) for j in range(p)]


def robust_se(X: list, y: list) -> list:
    return _sandwich_se(X, y, 0)


def newey_west_se(X: list, y: list, lags: int) -> list:
    return _sandwich_se(X, y, lags)
