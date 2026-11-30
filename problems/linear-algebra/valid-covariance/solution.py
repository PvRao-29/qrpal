"""Cholesky, positive semidefiniteness, and the range of a third correlation.

Cholesky. Match A = L L' one column at a time. For column j:

    L_jj = sqrt(A_jj - sum_{k<j} L_jk^2)              (the pivot under the square root must be positive)
    L_ij = (A_ij - sum_{k<j} L_ik L_jk) / L_jj        for i > j

A symmetric matrix is positive definite iff every pivot is positive, so a pivot below 1e-9 means "not PD".

PSD test. Plain Cholesky cannot continue past a zero pivot, but a singular PSD matrix is still valid. Eliminate
symmetrically, always pivoting on the largest remaining diagonal entry (which keeps the Schur complement PSD
whenever A is):
  * any remaining diagonal entry below -1e-9: not PSD (e_i' S e_i < 0);
  * largest remaining diagonal entry below 1e-9: a PSD matrix with a zero diagonal is the zero matrix, so the
    answer is whether every remaining entry is (numerically) zero;
  * otherwise eliminate that row/column and repeat.

Third correlation. Standardise X, Y, Z and regard them as unit vectors; correlation = cosine of the angle.
With t1 = acos a the angle between X and Y, and t2 = acos b the angle between Y and Z, the angle between X and Z
is squeezed between |t1 - t2| and t1 + t2 (folded back if the sum passes 180 degrees, which leaves its cosine
unchanged). So corr(X, Z) runs from cos(t1 + t2) to cos(t1 - t2):

    a b -+ sqrt((1 - a^2)(1 - b^2))

The same interval comes from requiring det of the 3x3 correlation matrix, 1 + 2abc - a^2 - b^2 - c^2, to be
non-negative: a quadratic in c with exactly these roots.

Time O(n^3), space O(n^2); O(1) for the range.
"""
import math

EPS = 1e-9


def cholesky(A):
    n = len(A)
    if any(abs(A[i][j] - A[j][i]) > EPS for i in range(n) for j in range(i)):
        return None
    L = [[0.0] * n for _ in range(n)]
    for j in range(n):
        d = A[j][j] - sum(L[j][k] ** 2 for k in range(j))
        if d < EPS:
            return None
        L[j][j] = math.sqrt(d)
        for i in range(j + 1, n):
            L[i][j] = (A[i][j] - sum(L[i][k] * L[j][k] for k in range(j))) / L[j][j]
    return L


def is_positive_semidefinite(A) -> bool:
    S = [[float(v) for v in row] for row in A]
    left = list(range(len(S)))
    while left:
        if any(S[i][i] < -EPS for i in left):
            return False
        p = max(left, key=lambda i: S[i][i])
        if S[p][p] < EPS:
            return all(abs(S[i][j]) < EPS for i in left for j in left)
        left.remove(p)
        for i in left:
            f = S[i][p] / S[p][p]
            for j in left:
                S[i][j] -= f * S[p][j]
    return True


def third_corr_range(a: float, b: float) -> list:
    s = math.sqrt(max(0.0, (1.0 - a * a) * (1.0 - b * b)))
    return [a * b - s, a * b + s]
