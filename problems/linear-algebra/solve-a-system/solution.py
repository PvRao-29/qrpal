"""Solving a square linear system by Gaussian elimination with partial pivoting.

Forward elimination. Work on the augmented matrix [A | B], column by column. In column c take the row (at or
below row c) whose entry has the largest absolute value, swap it into place, and subtract multiples of it from
the rows below so that the column becomes zero under the pivot. None of these row operations changes the set
of solutions. If the best available pivot is below 1e-9 in absolute value, the columns of A are dependent: A is
singular and there is no unique solution.

Back substitution. The system is now upper triangular, U x = c. Solve from the last row up:

    x_i = (c_i - sum_{j > i} U_ij x_j) / U_ii

Several right-hand sides. Every row operation is decided by A alone, so carry all the right-hand sides along as
extra columns: one elimination, O(n^3), then one O(n^2) back substitution per column. The inverse is the case
B = I. Eliminating once and substituting k times is the point of an LU factorisation; forming A^-1 and
multiplying costs about three times as much as one solve and is less accurate.

Time O(n^3 + k n^2), space O(n (n + k)), for k right-hand sides.
"""

EPS = 1e-9


def solve_many(A, B):
    n, k = len(A), len(B[0])
    M = [[float(v) for v in A[i]] + [float(v) for v in B[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda i: abs(M[i][c]))
        if abs(M[p][c]) < EPS:
            return None
        M[c], M[p] = M[p], M[c]
        pivot_row = M[c]
        for i in range(c + 1, n):
            f = M[i][c] / pivot_row[c]
            if f != 0.0:
                row = M[i]
                for j in range(c, n + k):
                    row[j] -= f * pivot_row[j]
    X = [[0.0] * k for _ in range(n)]
    for col in range(k):
        for i in range(n - 1, -1, -1):
            s = M[i][n + col] - sum(M[i][j] * X[j][col] for j in range(i + 1, n))
            X[i][col] = s / M[i][i]
    return X


def solve(A, b):
    X = solve_many(A, [[v] for v in b])
    return None if X is None else [row[0] for row in X]


def inverse(A):
    n = len(A)
    return solve_many(A, [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)])
