"""Independent oracle for solve-a-system: Cramer's rule with exact determinants.

Entries are read as the decimals they are written as (0.1 is 1/10), which is what the statement means: its
singular test matrices are singular in exact arithmetic, and its non-singular ones are far from singular, so an
exact determinant of zero is exactly the statement's "pivot below 1e-9". Each unknown is det(A_j) / det(A), with
A_j the matrix with column j replaced by the right-hand side; determinants by fraction-free Bareiss elimination.
The inverse is solved one unit column at a time.
"""
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _det(M):
    M = [row[:] for row in M]
    n, sign, prev = len(M), 1, F(1)
    for k in range(n - 1):
        if M[k][k] == 0:
            sw = next((r for r in range(k + 1, n) if M[r][k] != 0), None)
            if sw is None:
                return F(0)
            M[k], M[sw] = M[sw], M[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                M[i][j] = (M[i][j] * M[k][k] - M[i][k] * M[k][j]) / prev
        prev = M[k][k]
    return sign * M[n - 1][n - 1]


def _solve(A, b):
    A = [[_q(x) for x in row] for row in A]
    d = _det(A)
    if d == 0:
        return None
    b = [_q(x) for x in b]
    return [float(_det([row[:j] + [b[i]] + row[j + 1:] for i, row in enumerate(A)]) / d) for j in range(len(A))]


def solve(A, b):
    return _solve(A, b)


def solve_many(A, B):
    cols = [_solve(A, [row[c] for row in B]) for c in range(len(B[0]))]
    if any(c is None for c in cols):
        return None
    return [[cols[c][i] for c in range(len(cols))] for i in range(len(A))]


def inverse(A):
    n = len(A)
    return solve_many(A, [[1 if i == j else 0 for j in range(n)] for i in range(n)])
