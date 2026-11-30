"""Omitted variables, measurement error and regression anatomy.

Short regression. The population slope of y on x1 alone is Cov(y, x1) / Var(x1). With
y = b1 x1 + b2 x2 + noise and the noise independent of both regressors,

    Cov(y, x1) = b1 Var(x1) + b2 Cov(x1, x2)
    slope      = b1 + b2 * Cov(x1, x2) / Var(x1) = b1 + b2 * rho * s2 / s1

i.e. long coefficient + (effect of the omitted variable) * (slope of the omitted variable on the included one).

Measurement error. Observing x + u with u independent of everything: Cov(y, x + u) = beta Var(x) and
Var(x + u) = Var(x) + Var(u), so the slope is beta * Var(x) / (Var(x) + Var(u)).

Regression anatomy (Frisch-Waugh-Lovell). Regress column j on the other columns (with an intercept) and keep
the residual r. Then the multiple-regression coefficient on column j is sum(r * y) / sum(r * r): r is orthogonal
to every other column, so only the part of y that loads on r survives.

partial_slope: time O(n k^2 + k^3), space O(k^2).
"""


def short_slope(b1: float, b2: float, rho: float, s1: float, s2: float) -> float:
    return b1 + b2 * rho * s2 / s1


def attenuated_slope(beta: float, var_x: float, var_noise: float) -> float:
    return beta * var_x / (var_x + var_noise)


def _solve(M, v):
    """Solve M z = v by Gaussian elimination with partial pivoting (M square, non-singular)."""
    p = len(M)
    aug = [list(map(float, row)) + [float(b)] for row, b in zip(M, v)]
    for c in range(p):
        piv = max(range(c, p), key=lambda r: abs(aug[r][c]))
        aug[c], aug[piv] = aug[piv], aug[c]
        for r in range(c + 1, p):
            f = aug[r][c] / aug[c][c]
            if f != 0.0:
                aug[r] = [a - f * b for a, b in zip(aug[r], aug[c])]
    z = [0.0] * p
    for c in range(p - 1, -1, -1):
        z[c] = (aug[c][p] - sum(aug[c][m] * z[m] for m in range(c + 1, p))) / aug[c][c]
    return z


def _residual(Z, v):
    """Residual of v after least-squares projection on the columns of Z (rows of Z are observations)."""
    n, p = len(Z), len(Z[0])
    gram = [[sum(Z[i][a] * Z[i][b] for i in range(n)) for b in range(p)] for a in range(p)]
    moment = [sum(Z[i][a] * v[i] for i in range(n)) for a in range(p)]
    coef = _solve(gram, moment)
    return [v[i] - sum(Z[i][a] * coef[a] for a in range(p)) for i in range(n)]


def partial_slope(X: list, y: list, j: int) -> float:
    others = [[1.0] + [float(v) for m, v in enumerate(row) if m != j] for row in X]
    r = _residual(others, [float(row[j]) for row in X])
    return sum(a * b for a, b in zip(r, y)) / sum(a * a for a in r)
