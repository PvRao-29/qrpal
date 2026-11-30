"""Engle-Granger two-step cointegration test, with the augmented Dickey-Fuller t-statistic.

Step 1: OLS of y on (1, x) gives alpha, beta and the residual spread e_t = y_t - alpha - beta x_t.
Step 2: the ADF regression on e (no constant: the residuals already have mean zero),
    de_t = gamma e_{t-1} + sum_{j=1..p} delta_j de_{t-j} + eps_t,      t = p+1, ..., n-1   (de_t = e_t - e_{t-1}),
fitted by OLS on its m = n - 1 - p rows and k = p + 1 columns. With s^2 = RSS / (m - k) and
se(gamma)^2 = s^2 [(X'X)^-1]_{11}, the statistic is t = gamma / se(gamma). Under "no cointegration" e has a unit root,
gamma = 0, and t follows a non-standard (Engle-Granger) distribution, more negative than Dickey-Fuller's because
step 1 chose the most stationary-looking combination: about -3.34 at 5% for two series, against -2.86 for a series
whose hedge ratio was fixed in advance (adf_stat with a constant), and -1.65 for a naive one-sided t-test.

Degenerate cases: a perfect step-1 fit (residual sum of squares <= 1e-12 Syy) or a perfect ADF fit (RSS <= 1e-20
times the sum of squared changes) has no statistic.

Time O(n k^2 + k^3), space O(n k).
"""
import math


def _solve(a, b):
    """Gaussian elimination with partial pivoting; None if singular."""
    k = len(a)
    m = [row[:] + [v] for row, v in zip(a, b)]
    scale = max(abs(v) for row in a for v in row) or 1.0
    for c in range(k):
        p = max(range(c, k), key=lambda r: abs(m[r][c]))
        if abs(m[p][c]) <= 1e-13 * scale:
            return None
        m[c], m[p] = m[p], m[c]
        for r in range(c + 1, k):
            f = m[r][c] / m[c][c]
            for j in range(c, k + 1):
                m[r][j] -= f * m[c][j]
    x = [0.0] * k
    for c in range(k - 1, -1, -1):
        x[c] = (m[c][k] - sum(m[c][j] * x[j] for j in range(c + 1, k))) / m[c][c]
    return x


def _adf(series, lags, const):
    n, p = len(series), lags
    d = [series[t] - series[t - 1] for t in range(1, n)]          # d[t-1] = change at t
    rows, ys = [], []
    for t in range(p + 1, n):
        rows.append([series[t - 1]] + [d[t - 1 - j] for j in range(1, p + 1)] + ([1.0] if const else []))
        ys.append(d[t - 1])
    m, k = len(rows), p + 1 + (1 if const else 0)
    if m - k < 1:
        return None
    xtx = [[math.fsum(r[i] * r[j] for r in rows) for j in range(k)] for i in range(k)]
    xty = [math.fsum(r[i] * v for r, v in zip(rows, ys)) for i in range(k)]
    coef = _solve(xtx, xty)
    if coef is None:
        return None
    rss = math.fsum((v - sum(c * x for c, x in zip(coef, r))) ** 2 for r, v in zip(rows, ys))
    if rss <= 1e-20 * math.fsum(v * v for v in ys):
        return None
    e1 = [1.0] + [0.0] * (k - 1)
    inv11 = _solve(xtx, e1)[0]                                    # [(X'X)^-1]_{11}
    s2 = rss / (m - k)
    return coef[0] / math.sqrt(s2 * inv11)


def adf_stat(series, lags):
    return _adf(series, lags, False)


def adf_stat_const(series, lags):
    return _adf(series, lags, True)


def engle_granger(y, x, lags):
    n = len(x)
    if n < 2:
        return None
    xb, yb = math.fsum(x) / n, math.fsum(y) / n
    sxx = math.fsum((u - xb) ** 2 for u in x)
    if sxx == 0:
        return None
    beta = math.fsum((u - xb) * (v - yb) for u, v in zip(x, y)) / sxx
    alpha = yb - beta * xb
    e = [v - alpha - beta * u for u, v in zip(x, y)]
    if math.fsum(r * r for r in e) <= 1e-12 * math.fsum((v - yb) ** 2 for v in y):
        return None
    t = adf_stat(e, lags)
    return None if t is None else [beta, alpha, t]
