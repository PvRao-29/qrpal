"""Independent oracle for known-eigenvalues: build each matrix and diagonalise it numerically (cyclic Jacobi).

- 2x2, rank one, equicorrelation: the matrix itself, all eigenvalues by Jacobi rotations, largest first;
- min_equicorrelation: bisection on rho for the smallest eigenvalue of the actual equicorrelation matrix to reach 0
  (n <= 40);
- inverse and shift: hide the given spectrum in a non-diagonal matrix A = Q diag(eigs) Q' with a Householder
  reflection Q, invert A by Gauss-Jordan, add c I, and diagonalise the result.
"""
import math


def _jacobi(S):
    S = [row[:] for row in S]
    m = len(S)
    for _ in range(100):
        off = sum(S[i][j] ** 2 for i in range(m) for j in range(m) if i != j)
        if off < 1e-30:
            break
        for p in range(m):
            for q in range(p + 1, m):
                if abs(S[p][q]) < 1e-300:
                    continue
                theta = 0.5 * math.atan2(2 * S[p][q], S[q][q] - S[p][p])
                c, s = math.cos(theta), math.sin(theta)
                for k in range(m):
                    sp, sq = S[k][p], S[k][q]
                    S[k][p], S[k][q] = c * sp - s * sq, s * sp + c * sq
                for k in range(m):
                    sp, sq = S[p][k], S[q][k]
                    S[p][k], S[q][k] = c * sp - s * sq, s * sp + c * sq
    return sorted((S[i][i] for i in range(m)), reverse=True)


def eigs_2x2(a, b, d):
    return _jacobi([[float(a), float(b)], [float(b), float(d)]])


def eigs_rank_one(v):
    return _jacobi([[float(x) * float(y) for y in v] for x in v])


def _equi(n, rho):
    return [[1.0 if i == j else float(rho) for j in range(n)] for i in range(n)]


def eigs_equicorrelation(n, rho):
    return _jacobi(_equi(n, rho))


def min_equicorrelation(n):
    lo, hi = -1.0, 0.0                      # at rho = 0 the matrix is the identity (PSD)
    for _ in range(80):
        mid = (lo + hi) / 2
        if _jacobi(_equi(n, mid))[-1] >= -1e-13:
            hi = mid
        else:
            lo = mid
    return hi


def eigs_inverse_and_shift(eigs, c):
    n = len(eigs)
    v = [1.0 + 0.37 * i for i in range(n)]
    vv = sum(x * x for x in v)
    Q = [[(1.0 if i == j else 0.0) - 2 * v[i] * v[j] / vv for j in range(n)] for i in range(n)]
    A = [[sum(Q[i][k] * eigs[k] * Q[j][k] for k in range(n)) for j in range(n)] for i in range(n)]
    M = [A[i][:] + [1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        d = M[col][col]
        M[col] = [x / d for x in M[col]]
        for r in range(n):
            if r != col:
                f = M[r][col]
                M[r] = [x - f * y for x, y in zip(M[r], M[col])]
    inv = [row[n:] for row in M]
    B = [[(inv[i][j] + inv[j][i]) / 2 + (c if i == j else 0.0) for j in range(n)] for i in range(n)]
    return _jacobi(B)


TOLERANCE = {"rtol": 1e-9, "atol": 1e-9}


def covers(t):
    return t["call"] != "min_equicorrelation" or t["args"][0] <= 40
