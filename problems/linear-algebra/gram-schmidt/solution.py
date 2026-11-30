"""QR factorisation by (modified) Gram-Schmidt.

Take the columns a_1, ..., a_n of A one at a time. From a_j remove its component along each direction already
found, and normalise what is left:

    v   = a_j - sum_{i<j} (q_i . a_j) q_i        r_ij = q_i . a_j   (i < j)
    r_jj = |v|                                   q_j  = v / r_jj

Rearranged, a_j = sum_{i<=j} r_ij q_i: column j of A is a combination of the first j columns of Q, which is
exactly A = Q R with R upper triangular. Taking r_jj = |v| > 0 fixes the sign of every q_j, and with that
convention the factorisation is unique (R is the transpose of the Cholesky factor of A'A).

If |v| is (numerically) zero, a_j lies in the span of the earlier columns: the columns are dependent.

"Modified" Gram-Schmidt subtracts each projection from the running remainder v instead of computing every
coefficient from the original a_j. In exact arithmetic the two are identical; in floating point the modified
form loses far less orthogonality.

orthonormal_basis is the same loop, except that a vector with no remainder is skipped instead of being fatal.

Time O(m n^2), space O(m n).
"""
import math

EPS = 1e-9


def _dot(u, v):
    return sum(a * b for a, b in zip(u, v))


def qr(A):
    m, n = len(A), len(A[0])
    if n > m:
        return None                                   # more than m vectors in R^m are always dependent
    q_cols = []
    R = [[0.0] * n for _ in range(n)]
    for j in range(n):
        v = [float(A[i][j]) for i in range(m)]
        for i, q in enumerate(q_cols):
            R[i][j] = _dot(q, v)
            v = [a - R[i][j] * b for a, b in zip(v, q)]
        length = math.sqrt(_dot(v, v))
        if length < EPS:
            return None
        R[j][j] = length
        q_cols.append([a / length for a in v])
    Q = [[q_cols[j][i] for j in range(n)] for i in range(m)]
    return [Q, R]


def orthonormal_basis(vectors):
    basis = []
    for vec in vectors:
        v = [float(a) for a in vec]
        for q in basis:
            c = _dot(q, v)
            v = [a - c * b for a, b in zip(v, q)]
        length = math.sqrt(_dot(v, v))
        if length >= EPS:
            basis.append([a / length for a in v])
    return basis
