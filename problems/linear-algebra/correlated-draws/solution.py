"""Correlated draws, whitening and Mahalanobis distance from one Cholesky factor.

Cholesky. cov = L L' with L lower triangular and a positive diagonal. Matching entries column by column:

    L_jj = sqrt(cov_jj - sum_{k<j} L_jk^2)
    L_ij = (cov_ij - sum_{k<j} L_ik L_jk) / L_jj        (i > j)

Correlate. If z has independent entries with variance 1, Cov(z) = I, and for any matrix M, Cov(M z) = M M'.
So x = L z has covariance L L' = cov.

Whiten. The reverse map z = L^-1 x is found without any inverse: L z = x is a triangular system, solved from
the top down (forward substitution):

    z_i = (x_i - sum_{k<i} L_ik z_k) / L_ii

Mahalanobis. With d = x - mu and cov^-1 = L'^-1 L^-1,

    d' cov^-1 d = (L^-1 d)' (L^-1 d) = |L^-1 d|^2

so the distance is the ordinary length of the whitened deviation.

Time O(n^3) for the factorisation, O(n^2) for each product or solve. Space O(n^2).
"""
import math


def _cholesky(A):
    n = len(A)
    L = [[0.0] * n for _ in range(n)]
    for j in range(n):
        L[j][j] = math.sqrt(A[j][j] - sum(L[j][k] ** 2 for k in range(j)))
        for i in range(j + 1, n):
            L[i][j] = (A[i][j] - sum(L[i][k] * L[j][k] for k in range(j))) / L[j][j]
    return L


def _forward(L, b):
    """Solve L y = b for lower-triangular L."""
    y = []
    for i in range(len(b)):
        y.append((b[i] - sum(L[i][k] * y[k] for k in range(i))) / L[i][i])
    return y


def correlate(cov, z):
    L = _cholesky(cov)
    return [sum(L[i][k] * z[k] for k in range(i + 1)) for i in range(len(z))]


def whiten(cov, x):
    return _forward(_cholesky(cov), x)


def mahalanobis(x, mu, cov) -> float:
    y = _forward(_cholesky(cov), [a - b for a, b in zip(x, mu)])
    return math.sqrt(sum(v * v for v in y))
