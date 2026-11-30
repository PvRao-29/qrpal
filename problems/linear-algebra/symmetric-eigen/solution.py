"""All eigenvalues of a symmetric matrix by cyclic Jacobi rotations, and spectral repair of a correlation matrix.

Jacobi. If J is orthogonal, J' A J has the same eigenvalues as A. Take J to be a rotation by an angle t in the
(p, q) coordinate plane. Only rows and columns p and q change, and the new (p, q) entry is

    (c^2 - s^2) a_pq + c s (a_pp - a_qq),        c = cos t, s = sin t

which vanishes when  (c^2 - s^2) / (c s) = (a_qq - a_pp) / a_pq,  i.e.  cot(2t) = theta = (a_qq - a_pp) / (2 a_pq).
With tan t = T this reads T^2 + 2 theta T - 1 = 0; the root of smaller size, T = sign(theta) / (|theta| +
sqrt(theta^2 + 1)), keeps the rotation small. Then c = 1 / sqrt(T^2 + 1), s = T c.

Each rotation moves 2 a_pq^2 from the off-diagonal part to the diagonal (the Frobenius norm is preserved), so
sweeping over all pairs drives the off-diagonal part to zero; convergence is quadratic once it is small, about
6-10 sweeps in practice. Repeated, zero, negative or nearly equal eigenvalues cause no difficulty, and the
accumulated product of the rotations is an orthonormal set of eigenvectors: A = V diag(lambda) V'.

Repair. With C = V diag(lambda) V', clip the spectrum and rebuild:

    B = V diag(max(lambda, floor)) V',        R_ij = B_ij / sqrt(B_ii B_jj)

B is the matrix function x -> max(x, floor) applied to C, so it does not depend on which orthonormal eigenvectors
were found. B - C is positive semidefinite, hence B_ii >= C_ii = 1 and the rescaling is always defined.

Time O(n^3) per sweep, space O(n^2).
"""
import math


def _jacobi(A):
    """Returns (lam, V): A = V diag(lam) V', the columns of V orthonormal. lam is in no particular order."""
    n = len(A)
    S = [[float(v) for v in row] for row in A]
    V = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for _ in range(100):
        off = sum(S[i][j] ** 2 for i in range(n) for j in range(i + 1, n))
        total = off + sum(S[i][i] ** 2 for i in range(n))
        if off <= 1e-30 * total:                 # also true for the zero matrix
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if S[p][q] == 0.0:
                    continue
                theta = (S[q][q] - S[p][p]) / (2.0 * S[p][q])
                t = math.copysign(1.0, theta) / (abs(theta) + math.sqrt(theta * theta + 1.0))
                c = 1.0 / math.sqrt(t * t + 1.0)
                s = t * c
                for k in range(n):               # columns p and q:  S <- S J
                    a, b = S[k][p], S[k][q]
                    S[k][p], S[k][q] = c * a - s * b, s * a + c * b
                for k in range(n):               # rows p and q:     S <- J' S
                    a, b = S[p][k], S[q][k]
                    S[p][k], S[q][k] = c * a - s * b, s * a + c * b
                S[p][q] = S[q][p] = 0.0
                for k in range(n):               # accumulate eigenvectors: V <- V J
                    a, b = V[k][p], V[k][q]
                    V[k][p], V[k][q] = c * a - s * b, s * a + c * b
    return [S[i][i] for i in range(n)], V


def eigenvalues(A) -> list:
    lam, _ = _jacobi(A)
    return sorted(lam, reverse=True)


def repair_correlation(C, floor) -> list:
    n = len(C)
    lam, V = _jacobi(C)
    lifted = [max(x, floor) for x in lam]
    B = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            B[i][j] = B[j][i] = sum(lifted[k] * V[i][k] * V[j][k] for k in range(n))
    d = [math.sqrt(B[i][i]) for i in range(n)]
    return [[1.0 if i == j else B[i][j] / (d[i] * d[j]) for j in range(n)] for i in range(n)]
