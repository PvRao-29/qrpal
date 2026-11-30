"""Independent oracle for Leave-One-Out Without Refitting: refit. For every row, fit OLS (or ridge) on the other
n - 1 rows in exact fractions, predict the left-out row, and average the squared misses. A refit whose remaining
design is rank deficient (exactly singular normal equations) makes the answer None. This is the n-regressions
definition the problem forbids for speed, so it only covers designs up to 120 rows; the two large hidden cases
are skipped.
"""
from fractions import Fraction as F


def covers(t):
    return len(t["args"][1]) <= 120


def _solve(M, b):
    n = len(M)
    aug = [row[:] + [v] for row, v in zip(M, b)]
    for c in range(n):
        piv = next((r for r in range(c, n) if aug[r][c] != 0), None)
        if piv is None:
            return None
        aug[c], aug[piv] = aug[piv], aug[c]
        for r in range(n):
            if r != c and aug[r][c] != 0:
                f = aug[r][c] / aug[c][c]
                aug[r] = [x - f * z for x, z in zip(aug[r], aug[c])]
    return [aug[i][n] / aug[i][i] for i in range(n)]


def _loo(A, y, lam):
    n, p = len(A), len(A[0])
    total = F(0)
    for i in range(n):
        rows = [A[j] for j in range(n) if j != i]
        ys = [y[j] for j in range(n) if j != i]
        gram = [[sum(r[a] * r[b] for r in rows) + (lam if a == b else 0) for b in range(p)] for a in range(p)]
        beta = _solve(gram, [sum(r[a] * v for r, v in zip(rows, ys)) for a in range(p)])
        if beta is None:
            return None
        total += (y[i] - sum(b * x for b, x in zip(beta, A[i]))) ** 2
    return float(total / n)


def loocv_mse(X, y):
    return _loo([[F(1)] + [F(v) for v in row] for row in X], [F(v) for v in y], F(0))


def loocv_ridge(X, y, lam):
    return _loo([[F(v) for v in row] for row in X], [F(v) for v in y], F(lam))
