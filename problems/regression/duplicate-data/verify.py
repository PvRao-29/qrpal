"""Independent oracle for You Stacked the Data Twice: run the experiment.

Build a full-rank design with n rows and p coefficients (intercept plus p - 1 deterministic, non-collinear
regressors) and a response, fit it, stack it `copies` times, refit, all in exact fractions. The standard error of
a coefficient is sqrt(sigma2 [(A'A)^-1]_jj), with [(A'A)^-1]_jj = 1 / RSS_j by Frisch-Waugh. The measured ratio of
the stacked to the original standard error is applied to the given `se`; the coefficient and R^2 are taken from
the experiment as "unchanged" only if they really are. Cases with more than 1000 stacked rows are skipped.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _solve(M, b):
    n = len(M)
    aug = [row[:] + [v] for row, v in zip(M, b)]
    for c in range(n):
        piv = next(r for r in range(c, n) if aug[r][c] != 0)
        aug[c], aug[piv] = aug[piv], aug[c]
        for r in range(n):
            if r != c and aug[r][c] != 0:
                f = aug[r][c] / aug[c][c]
                aug[r] = [x - f * y for x, y in zip(aug[r], aug[c])]
    return [aug[i][n] / aug[i][i] for i in range(n)]


def _ls(cols, y):
    k = len(cols)
    if k == 0:
        return [], sum(v * v for v in y)
    gram = [[sum(a * b for a, b in zip(cols[i], cols[j])) for j in range(k)] for i in range(k)]
    beta = _solve(gram, [sum(a * b for a, b in zip(c, y)) for c in cols])
    rss = sum((yi - sum(beta[j] * cols[j][i] for j in range(k))) ** 2 for i, yi in enumerate(y))
    return beta, rss


def _design(n, p):
    cols = [[F(1)] * n]
    for j in range(1, p):
        cols.append([F(((i + 1) ** (j + 1) * 7919 + 31 * j) % 101) for i in range(n)])
    y = [F((i * i * 37 + 11 * i) % 53) for i in range(n)]
    return cols, y


def _stats(cols, y):
    n, p = len(y), len(cols)
    beta, rss = _ls(cols, y)
    j = 1 if p > 1 else 0
    rss_j = _ls(cols[:j] + cols[j + 1:], cols[j])[1]
    ybar = sum(y) / n
    tss = sum((v - ybar) ** 2 for v in y)
    return beta[j], (rss / (n - p)) / rss_j, 1 - rss / tss


def covers(t):
    if t["call"] == "after_duplication":
        return t["args"][2] * t["args"][4] <= 1000
    return True


def _experiment(n, p, copies):
    cols, y = _design(n, p)
    b1, v1, r1 = _stats(cols, y)
    b2, v2, r2 = _stats([c * copies for c in cols], y * copies)
    assert b1 == b2 and r1 == r2, "stacking moved the coefficient or R^2"
    return v2 / v1


def after_duplication(beta, se, n, p, copies):
    ratio = _experiment(n, p, copies)
    with localcontext() as c:
        c.prec = 40
        se_new = float(D(repr(se)) * (D(ratio.numerator) / D(ratio.denominator)).sqrt())
    return [beta, se_new, beta / se_new]


def r2_after_duplication(r2, copies):
    _experiment(12, 3, copies)          # asserts that R^2 does not move
    return r2


def adjusted_r2(r2, n, p):
    tss = F(1)
    rss = (1 - F(r2)) * tss
    return float(1 - (rss / (n - p)) / (tss / (n - 1)))
