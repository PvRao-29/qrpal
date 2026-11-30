"""Independent oracle for standardise-without-leaking: column means and sample variances in exact fractions (variance
by the pairwise identity), z-scores with 40-digit square roots, and the leak gap as an exact-arithmetic difference
of the two z-scores (each formed with its own scaler)."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _col_stats(rows, j):
    col = [F(r[j]) for r in rows]
    n = len(col)
    mean = sum(col) / n
    var = sum((col[a] - col[b]) ** 2 for a in range(n) for b in range(a + 1, n)) / (n * (n - 1))
    return mean, var


def _sqrt(fr):
    return D(fr.numerator).sqrt() / D(fr.denominator).sqrt()


def _dec(fr):
    return D(fr.numerator) / D(fr.denominator)


def fit_scaler(X_train):
    with localcontext() as c:
        c.prec = 40
        stats = [_col_stats(X_train, j) for j in range(len(X_train[0]))]
        return [[float(m) for m, _ in stats], [float(_sqrt(v)) for _, v in stats]]


def transform(X, scaler):
    means, sds = scaler
    with localcontext() as c:
        c.prec = 40
        return [[float(_dec(F(v) - F(m)) / D(s)) if s > 0 else 0.0 for v, m, s in zip(row, means, sds)] for row in X]


def leak_gap(X_train, X_test):
    row, pooled = X_test[0], list(X_train) + list(X_test)
    out = []
    with localcontext() as c:
        c.prec = 50
        for j in range(len(row)):
            x = F(row[j])
            m1, v1 = _col_stats(X_train, j)
            m2, v2 = _col_stats(pooled, j)
            z1 = _dec(x - m1) / _sqrt(v1) if v1 > 0 else D(0)
            z2 = _dec(x - m2) / _sqrt(v2) if v2 > 0 else D(0)
            out.append(float(z1 - z2))
    return out


def covers(t):
    return len(t["args"][0]) <= 1500
