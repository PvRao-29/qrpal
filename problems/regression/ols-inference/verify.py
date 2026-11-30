"""Independent oracle for OLS with Standard Errors, in exact rational arithmetic.

- beta: the normal equations solved by exact Gaussian elimination; "singular" means exactly rank deficient, which
  also checks that the statement's 1e-9 pivot tolerance never misfires on a test design;
- standard errors without any inverse: by Frisch-Waugh, [(A'A)^-1]_jj = 1 / RSS_j, where RSS_j is the residual
  sum of squares from regressing column j of A on all the other columns;
- prediction_se: h0 = a' w with w solving (A'A) w = a, again by elimination.
Square roots at 40 digits.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _solve(M, b):
    """Exact solution of M x = b, or None if M is singular."""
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
                aug[r] = [x - f * y for x, y in zip(aug[r], aug[c])]
    return [aug[i][n] / aug[i][i] for i in range(n)]


def _ls(cols, y):
    """Least squares of y on the given columns: (coefficients, RSS), or None if the columns are dependent."""
    k = len(cols)
    gram = [[sum(a * b for a, b in zip(cols[i], cols[j])) for j in range(k)] for i in range(k)]
    beta = _solve(gram, [sum(a * b for a, b in zip(c, y)) for c in cols])
    if beta is None:
        return None
    rss = sum((yi - sum(beta[j] * cols[j][i] for j in range(k))) ** 2 for i, yi in enumerate(y))
    return beta, rss


def _sqrt(fr):
    with localcontext() as c:
        c.prec = 40
        return float((D(fr.numerator) / D(fr.denominator)).sqrt())


def _setup(X, y):
    n = len(y)
    cols = [[F(1)] * n] + [[F(row[j]) for row in X] for j in range(len(X[0]))]
    if n <= len(cols):
        return None
    fit = _ls(cols, [F(v) for v in y])
    if fit is None:
        return None
    return cols, fit[0], fit[1] / (n - len(cols)), fit[1]


def ols(X, y):
    s = _setup(X, y)
    if s is None:
        return None
    cols, beta, sigma2, rss = s
    se = []
    for j in range(len(cols)):
        others = cols[:j] + cols[j + 1:]
        rss_j = _ls(others, cols[j])[1] if others else sum(v * v for v in cols[j])
        se.append(sigma2 / rss_j)
    ybar = sum(F(v) for v in y) / len(y)
    tss = sum((F(v) - ybar) ** 2 for v in y)
    return {"beta": [float(b) for b in beta], "se": [_sqrt(v) for v in se],
            "t": [float(b) / _sqrt(v) for b, v in zip(beta, se)], "r2": float(1 - rss / tss), "sigma2": float(sigma2)}


def prediction_se(X, y, x0):
    s = _setup(X, y)
    if s is None:
        return None
    cols, _, sigma2, _ = s
    k = len(cols)
    gram = [[sum(a * b for a, b in zip(cols[i], cols[j])) for j in range(k)] for i in range(k)]
    a = [F(1)] + [F(v) for v in x0]
    w = _solve(gram, a)
    h0 = sum(p * q for p, q in zip(a, w))
    return [_sqrt(sigma2 * h0), _sqrt(sigma2 * (1 + h0))]
