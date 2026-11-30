"""How many solutions does A x = b have?

Row-reduce the augmented matrix [A | b], choosing pivots only in the columns of A (partial pivoting: the
largest remaining entry of the column; anything below 1e-9 in absolute value counts as zero).

    r = number of pivots = rank(A)

  * a row that has become 0 = (non-zero)  <=>  rank([A | b]) > rank(A)  <=>  b is outside the column space: "none"
  * otherwise b is in the column space, and the solution set is x0 + null space, of dimension n - r:
        r == n  -> "one"          r < n  -> "infinite"

rank(A) is the pivot count; nullity(A) = n - rank(A) (rank-nullity, n = number of columns).

Time O(m n min(m, n)), space O(m n).
"""

EPS = 1e-9


def _eliminate(M, ncols):
    """Forward elimination on a float copy of M, pivoting in the first ncols columns. Returns (pivot count, reduced copy)."""
    M = [[float(v) for v in row] for row in M]
    m, r = len(M), 0
    for c in range(ncols):
        if r == m:
            break
        p = max(range(r, m), key=lambda i: abs(M[i][c]))
        if abs(M[p][c]) < EPS:
            continue                       # no pivot in this column: a free variable
        M[r], M[p] = M[p], M[r]
        for i in range(r + 1, m):
            f = M[i][c] / M[r][c]
            if f != 0.0:
                M[i] = [x - f * y for x, y in zip(M[i], M[r])]
        r += 1
    return r, M


def count_solutions(A, b) -> str:
    n = len(A[0])
    r, M = _eliminate([list(row) + [bi] for row, bi in zip(A, b)], n)
    if any(abs(row[n]) >= EPS for row in M[r:]):      # 0 = non-zero: inconsistent
        return "none"
    return "one" if r == n else "infinite"


def rank(A) -> int:
    return _eliminate(A, len(A[0]))[0]


def nullity(A) -> int:
    return len(A[0]) - rank(A)
