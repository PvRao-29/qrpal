"""OLS with standard errors, from the normal equations.

Let A = [1 | X] (n rows, p = k + 1 columns). Minimising |y - A b|^2 gives the normal equations
A'A b = A'y, so b = (A'A)^-1 A'y. With residuals e = y - A b:

    sigma2 = e'e / (n - p)                  unbiased estimate of the error variance
    Var(b) = sigma2 * (A'A)^-1              se_j = sqrt of its j-th diagonal entry,  t_j = b_j / se_j
    r2     = 1 - e'e / sum (y_i - ybar)^2

Follow-up: the fitted mean at x0 is a'b with a = [1, x0], so its variance is sigma2 * a'(A'A)^-1 a = sigma2 * h0.
A new observation adds its own independent noise: variance sigma2 * (1 + h0).

(A'A)^-1 comes from Gauss-Jordan elimination with partial pivoting; a pivot below 1e-9 times the largest
entry of A'A means the columns are linearly dependent.

Time O(n p^2 + p^3), space O(p^2).
"""
import math

SINGULAR = 1e-9


def _inverse(M):
    """Inverse of a square matrix by Gauss-Jordan with partial pivoting, or None if singular."""
    p = len(M)
    scale = max(abs(v) for row in M for v in row)
    if scale == 0:
        return None
    aug = [list(map(float, row)) + [1.0 if i == j else 0.0 for j in range(p)] for i, row in enumerate(M)]
    for c in range(p):
        piv = max(range(c, p), key=lambda r: abs(aug[r][c]))
        if abs(aug[piv][c]) < SINGULAR * scale:
            return None
        aug[c], aug[piv] = aug[piv], aug[c]
        d = aug[c][c]
        aug[c] = [v / d for v in aug[c]]
        for r in range(p):
            if r != c and aug[r][c] != 0.0:
                f = aug[r][c]
                aug[r] = [a - f * b for a, b in zip(aug[r], aug[c])]
    return [row[p:] for row in aug]


def _fit(X, y):
    """Returns (beta, sigma2, inverse of A'A, RSS) or None when the regression is not identified."""
    n = len(y)
    A = [[1.0] + [float(v) for v in row] for row in X]
    p = len(A[0])
    if n <= p:
        return None
    gram = [[sum(A[i][a] * A[i][b] for i in range(n)) for b in range(p)] for a in range(p)]
    inv = _inverse(gram)
    if inv is None:
        return None
    moment = [sum(A[i][a] * y[i] for i in range(n)) for a in range(p)]
    beta = [sum(inv[a][b] * moment[b] for b in range(p)) for a in range(p)]
    rss = sum((y[i] - sum(A[i][a] * beta[a] for a in range(p))) ** 2 for i in range(n))
    return beta, rss / (n - p), inv, rss


def ols(X: list, y: list) -> dict:
    fit = _fit(X, y)
    if fit is None:
        return None
    beta, sigma2, inv, rss = fit
    ybar = sum(y) / len(y)
    tss = sum((v - ybar) ** 2 for v in y)
    se = [math.sqrt(sigma2 * inv[j][j]) for j in range(len(beta))]
    return {
        "beta": beta,
        "se": se,
        "t": [b / s for b, s in zip(beta, se)],
        "r2": 1.0 - rss / tss,
        "sigma2": sigma2,
    }


def prediction_se(X: list, y: list, x0: list) -> list:
    fit = _fit(X, y)
    if fit is None:
        return None
    _, sigma2, inv, _ = fit
    a = [1.0] + [float(v) for v in x0]
    p = len(a)
    h0 = sum(a[i] * inv[i][j] * a[j] for i in range(p) for j in range(p))
    return [math.sqrt(sigma2 * h0), math.sqrt(sigma2 * (1.0 + h0))]
