"""Orthogonal projection onto the column space of A (m x n, full column rank).

The projection p = A beta is the point of the column space closest to y. At the closest point the residual
y - A beta is orthogonal to every column of A:

    A'(y - A beta) = 0    =>    (A'A) beta = A'y        (the normal equations)

A'A is symmetric positive definite when the columns are independent, so factor it once as A'A = L L' (Cholesky)
and solve by two triangular solves. No inverse is ever formed.

    project(A, y)        = A beta
    residual_norm(A, y)  = |y - A beta|        (computed from the residual vector, not from |y|^2 - |p|^2)

Leverage. The hat matrix is H = A (A'A)^-1 A', so with a_i' the i-th row of A

    h_ii = a_i' (L L')^-1 a_i = |L^-1 a_i|^2

one forward substitution per row. H is symmetric and idempotent, hence h_ii = sum_j h_ij^2 >= h_ii^2, which
puts each h_ii in [0, 1]; and trace(H) = trace((A'A)^-1 A'A) = n.

Time O(m n^2 + n^3), space O(m + n^2).
"""
import math


def _gram_cholesky(A):
    """Lower-triangular L with L L' = A'A."""
    m, n = len(A), len(A[0])
    G = [[sum(A[k][i] * A[k][j] for k in range(m)) for j in range(n)] for i in range(n)]
    L = [[0.0] * n for _ in range(n)]
    for j in range(n):
        L[j][j] = math.sqrt(G[j][j] - sum(L[j][k] ** 2 for k in range(j)))
        for i in range(j + 1, n):
            L[i][j] = (G[i][j] - sum(L[i][k] * L[j][k] for k in range(j))) / L[j][j]
    return L


def _forward(L, c):
    """Solve L z = c."""
    z = [0.0] * len(c)
    for i in range(len(c)):
        z[i] = (c[i] - sum(L[i][k] * z[k] for k in range(i))) / L[i][i]
    return z


def _backward(L, z):
    """Solve L' x = z."""
    n = len(z)
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (z[i] - sum(L[k][i] * x[k] for k in range(i + 1, n))) / L[i][i]
    return x


def project(A, y) -> list:
    m, n = len(A), len(A[0])
    L = _gram_cholesky(A)
    aty = [sum(A[k][j] * y[k] for k in range(m)) for j in range(n)]
    beta = _backward(L, _forward(L, aty))
    return [sum(A[k][j] * beta[j] for j in range(n)) for k in range(m)]


def residual_norm(A, y) -> float:
    p = project(A, y)
    return math.sqrt(sum((yi - pi) ** 2 for yi, pi in zip(y, p)))


def leverage(A) -> list:
    L = _gram_cholesky(A)
    return [sum(w * w for w in _forward(L, row)) for row in A]
