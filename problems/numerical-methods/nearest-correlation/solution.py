"""Higham's nearest correlation matrix: alternating projections with Dykstra's correction.

Two convex sets: S = symmetric positive semidefinite matrices, U = symmetric matrices with unit diagonal. The
nearest correlation matrix to A (Frobenius norm) is the projection of A onto S cap U.

Projections. P_U(X): set the diagonal to 1. P_S(X): eigendecompose X = Q diag(lam) Q^T and replace every negative
eigenvalue by 0 (this is the nearest PSD matrix in the Frobenius norm, since the norm is invariant under rotation
by Q).

Alternating P_S and P_U converges to *a* point of S cap U, generally not the nearest one. Dykstra's correction
fixes that for the set that is not affine: keep the increment dS that the last P_S step made, and remove it before
the next one:
    R = Y - dS;  X = P_S(R);  dS = X - R;  Y = P_U(X).
(U is affine, so its correction can be dropped.) The iterates converge to the projection of A onto S cap U.
Convergence is linear; we stop when X, Y and their difference have all settled to 1e-14 relative and return Y
symmetrised, with its exact unit diagonal.

Eigendecomposition: cyclic Jacobi rotations on the symmetric matrix, accumulating the rotations in Q.

Time O(n^3) per Jacobi sweep, a handful of sweeps per eigendecomposition, one per iteration.
"""
import math


def _eigh(A):
    n = len(A)
    M = [list(map(float, row)) for row in A]
    Q = [[float(i == j) for j in range(n)] for i in range(n)]
    for _ in range(100):
        off = sum(M[i][j] ** 2 for i in range(n) for j in range(n) if i != j)
        if off <= 1e-30 * sum(M[i][i] ** 2 for i in range(n)) or off == 0:
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if M[p][q] == 0:
                    continue
                theta = (M[q][q] - M[p][p]) / (2 * M[p][q])
                t = math.copysign(1.0, theta) / (abs(theta) + math.sqrt(theta * theta + 1))
                c = 1 / math.sqrt(t * t + 1)
                s = t * c
                for k in range(n):
                    a, b = M[k][p], M[k][q]
                    M[k][p], M[k][q] = c * a - s * b, s * a + c * b
                for k in range(n):
                    a, b = M[p][k], M[q][k]
                    M[p][k], M[q][k] = c * a - s * b, s * a + c * b
                for k in range(n):
                    a, b = Q[k][p], Q[k][q]
                    Q[k][p], Q[k][q] = c * a - s * b, s * a + c * b
    return [M[i][i] for i in range(n)], Q


def psd_projection(A: list) -> list:
    n = len(A)
    S = [[(A[i][j] + A[j][i]) / 2 for j in range(n)] for i in range(n)]
    lam, Q = _eigh(S)
    lp = [max(v, 0.0) for v in lam]
    return [[sum(Q[i][k] * lp[k] * Q[j][k] for k in range(n)) for j in range(n)] for i in range(n)]


def _fro(X):
    return math.sqrt(sum(v * v for row in X for v in row))


def nearest_correlation(A: list) -> list:
    n = len(A)
    Y = [list(map(float, row)) for row in A]
    dS = [[0.0] * n for _ in range(n)]
    X = Y
    for _ in range(100000):
        R = [[Y[i][j] - dS[i][j] for j in range(n)] for i in range(n)]
        Xn = psd_projection(R)
        dS = [[Xn[i][j] - R[i][j] for j in range(n)] for i in range(n)]
        Yn = [[1.0 if i == j else Xn[i][j] for j in range(n)] for i in range(n)]
        scale = _fro(Yn)
        dx = _fro([[Xn[i][j] - X[i][j] for j in range(n)] for i in range(n)])
        dy = _fro([[Yn[i][j] - Y[i][j] for j in range(n)] for i in range(n)])
        gap = _fro([[Yn[i][j] - Xn[i][j] for j in range(n)] for i in range(n)])
        X, Y = Xn, Yn
        if max(dx, dy, gap) <= 1e-14 * scale:
            break
    return [[1.0 if i == j else (Y[i][j] + Y[j][i]) / 2 for j in range(n)] for i in range(n)]
