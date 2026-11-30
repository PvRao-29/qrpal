"""Variance inflation factors.

Definition: regress column j on the other columns (with an intercept), call the fit R_j^2, and set
VIF_j = 1 / (1 - R_j^2). By Frisch-Waugh the coefficient on x_j in any regression that uses these columns has
variance sigma^2 / (S_jj (1 - R_j^2)), so VIF_j is the factor by which collinearity inflates that variance.

Shortcut used here: let C be the correlation matrix of the columns. Then VIF_j = [C^-1]_jj. (The j-th diagonal
entry of the inverse of a covariance matrix is 1 / (residual variance of x_j given the others); in correlation
units that residual variance is 1 - R_j^2.) One inversion gives every VIF.

A constant column, or a column that is an exact combination of the others, has 1 - R_j^2 = 0: return None.

Two standardised regressors with correlation rho: the centred X'X is n [[1, rho], [rho, 1]], whose inverse is
[[1, -rho], [-rho, 1]] / (n (1 - rho^2)). So each standard error is 1 / sqrt(1 - rho^2) times its rho = 0 value,
and the two coefficient estimates have correlation -rho.

Time O(n k^2 + k^3), space O(k^2).
"""
import math

TOL = 1e-9


def _inverse(M):
    """Gauss-Jordan inverse with partial pivoting; None if a pivot is numerically zero."""
    k = len(M)
    aug = [list(map(float, row)) + [1.0 if i == j else 0.0 for j in range(k)] for i, row in enumerate(M)]
    for c in range(k):
        piv = max(range(c, k), key=lambda r: abs(aug[r][c]))
        if abs(aug[piv][c]) < 1e-12:
            return None
        aug[c], aug[piv] = aug[piv], aug[c]
        d = aug[c][c]
        aug[c] = [v / d for v in aug[c]]
        for r in range(k):
            if r != c and aug[r][c] != 0.0:
                f = aug[r][c]
                aug[r] = [a - f * b for a, b in zip(aug[r], aug[c])]
    return [row[k:] for row in aug]


def vif(X: list) -> list:
    n, k = len(X), len(X[0])
    cols = [[float(row[j]) for row in X] for j in range(k)]
    if any(max(c) == min(c) for c in cols):
        return None                                   # constant column: collinear with the intercept
    centred = []
    for c in cols:
        m = sum(c) / n
        centred.append([v - m for v in c])
    norm = [math.sqrt(sum(v * v for v in c)) for c in centred]
    corr = [[sum(a * b for a, b in zip(centred[i], centred[j])) / (norm[i] * norm[j]) for j in range(k)] for i in range(k)]
    inv = _inverse(corr)
    if inv is None:
        return None
    out = [inv[j][j] for j in range(k)]
    if any(v <= 0 or 1.0 / v < TOL for v in out):     # 1 / VIF_j = 1 - R_j^2
        return None
    return out


def se_inflation(rho: float) -> float:
    if abs(rho) >= 1.0:
        return None
    return 1.0 / math.sqrt(1.0 - rho * rho)


def coef_correlation(rho: float) -> float:
    if abs(rho) >= 1.0:
        return None
    return 0.0 - rho
