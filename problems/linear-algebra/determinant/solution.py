"""Determinant by Gaussian elimination with partial pivoting.

Three row-operation rules are all that is needed:
  * adding a multiple of one row to another leaves the determinant unchanged,
  * swapping two rows flips its sign,
  * the determinant of a triangular matrix is the product of its diagonal.

So reduce A to upper-triangular form, tracking the sign: det = (-1)^(number of swaps) * product of pivots.
In each column pick the remaining entry of largest absolute value as the pivot (multipliers stay <= 1 in size,
which keeps rounding under control). If that entry is below 1e-9 the column has no pivot: A is singular, det = 0.

Follow-up. a I + b J, with J the all-ones matrix. J has rank one: J 1 = n 1, and J x = 0 for every x whose
entries sum to zero (an (n-1)-dimensional space). So a I + b J has eigenvalues a + n b (once) and a (n - 1
times), and the determinant is their product:

    det(a I + b J) = a^(n-1) (a + n b)

Time O(n^3) and space O(n^2) for det; O(log n) and O(1) for the closed form.
"""

EPS = 1e-9


def det(A) -> float:
    n = len(A)
    M = [[float(v) for v in row] for row in A]
    d = 1.0
    for c in range(n):
        p = max(range(c, n), key=lambda i: abs(M[i][c]))
        if abs(M[p][c]) < EPS:
            return 0.0
        if p != c:
            M[c], M[p] = M[p], M[c]
            d = -d
        pivot_row = M[c]
        pivot = pivot_row[c]
        d *= pivot
        for i in range(c + 1, n):
            f = M[i][c] / pivot
            if f != 0.0:
                row = M[i]
                for j in range(c + 1, n):
                    row[j] -= f * pivot_row[j]
    return d


def det_shifted_ones(n: int, a: float, b: float) -> float:
    return float(a ** (n - 1) * (a + n * b))
