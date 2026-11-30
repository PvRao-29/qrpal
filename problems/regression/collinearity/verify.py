"""Independent oracle for Collinear Regressors.

- vif: by its definition. First the exact rank of [1 | X] (exact elimination); if it is deficient the answer is
  None. Otherwise, for each column j, regress it on the other columns plus an intercept in exact fractions and
  take R_j^2 = 1 - RSS / TSS from the residuals. (The reference inverts the correlation matrix instead.)
- se_inflation and coef_correlation: on a concrete design (4 points, intercept plus two regressors with sample
  mean 0, sample variance 1 and correlation rho), compute (A'A)^-1 by Gauss-Jordan in 40-digit decimals and
  read the ratio of standard errors to the rho = 0 design, and the correlation of the two slope estimates.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _rank(cols):
    rows = [list(r) for r in zip(*cols)]
    rank, c = 0, 0
    m = len(cols)
    for c in range(m):
        piv = next((r for r in range(rank, len(rows)) if rows[r][c] != 0), None)
        if piv is None:
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        for r in range(len(rows)):
            if r != rank and rows[r][c] != 0:
                f = rows[r][c] / rows[rank][c]
                rows[r] = [a - f * b for a, b in zip(rows[r], rows[rank])]
        rank += 1
    return rank


def _rss(cols, y):
    k = len(cols)
    aug = [[sum(a * b for a, b in zip(cols[i], cols[j])) for j in range(k)] + [sum(a * b for a, b in zip(cols[i], y))]
           for i in range(k)]
    for c in range(k):
        piv = next(r for r in range(c, k) if aug[r][c] != 0)
        aug[c], aug[piv] = aug[piv], aug[c]
        for r in range(k):
            if r != c and aug[r][c] != 0:
                f = aug[r][c] / aug[c][c]
                aug[r] = [a - f * b for a, b in zip(aug[r], aug[c])]
    beta = [aug[i][k] / aug[i][i] for i in range(k)]
    return sum((yi - sum(beta[j] * cols[j][i] for j in range(k))) ** 2 for i, yi in enumerate(y))


def vif(X):
    n, k = len(X), len(X[0])
    one = [F(1)] * n
    cols = [[F(r[j]) for r in X] for j in range(k)]
    if _rank([one] + cols) < k + 1:
        return None
    out = []
    for j in range(k):
        y = cols[j]
        ybar = sum(y) / n
        tss = sum((v - ybar) ** 2 for v in y)
        r2 = 1 - _rss([one] + cols[:j] + cols[j + 1:], y) / tss
        out.append(float(1 / (1 - r2)))
    return out


def _inv3(rho):
    """(A'A)^-1 for A = [1, x1, x2] with x1, x2 of sample mean 0, sample variance 1, correlation rho (n = 4)."""
    u = [D(1), D(1), D(-1), D(-1)]
    v = [D(1), D(-1), D(1), D(-1)]
    s = (D(3) / 4).sqrt()                      # u, v have squared norm 4; sample variance (n - 1 = 3) becomes 1
    x1 = [a * s for a in u]
    x2 = [(rho * a + (1 - rho * rho).sqrt() * b) * s for a, b in zip(u, v)]
    A = [[D(1), a, b] for a, b in zip(x1, x2)]
    M = [[sum(r[i] * r[j] for r in A) for j in range(3)] + [D(int(i == j)) for j in range(3)] for i in range(3)]
    for c in range(3):
        piv = max(range(c, 3), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        d = M[c][c]
        M[c] = [x / d for x in M[c]]
        for r in range(3):
            if r != c:
                f = M[r][c]
                M[r] = [a - f * b for a, b in zip(M[r], M[c])]
    return [row[3:] for row in M]


def se_inflation(rho):
    if abs(rho) >= 1:
        return None
    with localcontext() as c:
        c.prec = 40
        return float((_inv3(D(repr(rho)))[1][1] / _inv3(D(0))[1][1]).sqrt())


def coef_correlation(rho):
    if abs(rho) >= 1:
        return None
    with localcontext() as c:
        c.prec = 40
        V = _inv3(D(repr(rho)))
        return float(V[1][2] / (V[1][1] * V[2][2]).sqrt())
