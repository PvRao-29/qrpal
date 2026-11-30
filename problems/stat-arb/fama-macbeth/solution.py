"""Fama-MacBeth: a cross-sectional regression every period, then a time-series t-test on the slopes.

Period t: regress the returns of the stocks present (return and all K exposures not None) on (1, x_1..x_K) by OLS
(normal equations, Gaussian elimination). A period counts if it has at least K + 2 such stocks and a non-singular
design. With lambda_t the (K + 1)-vector of coefficients over the T' used periods:
    estimate  lambda_bar = mean of lambda_t
    se        sd(lambda_t) / sqrt(T')           (sample sd, divisor T' - 1)
    t         lambda_bar / se                    (None for a component whose lambda_t never varies)
The point of the procedure: each period's slope is one draw, so the spread of the slopes over time measures the
estimate's uncertainty, including cross-sectional correlation of the residuals that pooled OLS ignores.

Newey-West (follow-up): slopes from adjacent periods can be correlated (overlapping returns, persistent
characteristics). With d_t = lambda_t - lambda_bar over the used periods in order,
    gamma_l = (1/T') sum_{t >= l} d_t d_{t-l},   Var(lambda_bar) = (gamma_0 + 2 sum_{l=1..L} (1 - l/(L+1)) gamma_l) / T'.

Time O(T (N K^2 + K^3) + T L), space O(T K).
"""
import math


def _solve(a, b):
    k = len(a)
    m = [row[:] + [v] for row, v in zip(a, b)]
    scale = max(abs(a[i][i]) for i in range(k)) or 1.0
    for c in range(k):
        p = max(range(c, k), key=lambda r: abs(m[r][c]))
        if abs(m[p][c]) <= 1e-12 * scale:
            return None
        m[c], m[p] = m[p], m[c]
        for r in range(c + 1, k):
            f = m[r][c] / m[c][c]
            for j in range(c, k + 1):
                m[r][j] -= f * m[c][j]
    x = [0.0] * k
    for c in range(k - 1, -1, -1):
        x[c] = (m[c][k] - math.fsum(m[c][j] * x[j] for j in range(c + 1, k))) / m[c][c]
    return x


def _slopes(returns, exposures):
    out = []
    for r_t, x_t in zip(returns, exposures):
        rows = [([1.0] + list(x), r) for r, x in zip(r_t, x_t)
                if r is not None and x is not None and all(v is not None for v in x)]
        if not rows:
            continue
        k = len(rows[0][0])
        if len(rows) < k + 1:          # k = K + 1 coefficients, so at least K + 2 stocks
            continue
        xtx = [[math.fsum(x[i] * x[j] for x, _ in rows) for j in range(k)] for i in range(k)]
        xty = [math.fsum(x[i] * y for x, y in rows) for i in range(k)]
        lam = _solve(xtx, xty)
        if lam is not None:
            out.append(lam)
    return out


def fama_macbeth(returns, exposures):
    lam = _slopes(returns, exposures)
    T = len(lam)
    if T < 2:
        return None
    k = len(lam[0])
    means = [math.fsum(l[j] for l in lam) / T for j in range(k)]
    ts = []
    for j in range(k):
        var = math.fsum((l[j] - means[j]) ** 2 for l in lam) / (T - 1)
        ts.append(None if var <= 0 else means[j] / math.sqrt(var / T))
    return [means, ts]


def fama_macbeth_nw(returns, exposures, lags):
    lam = _slopes(returns, exposures)
    T = len(lam)
    if T < 2:
        return None
    k = len(lam[0])
    out = []
    for j in range(k):
        m = math.fsum(l[j] for l in lam) / T
        d = [l[j] - m for l in lam]
        v = math.fsum(x * x for x in d) / T
        for l in range(1, min(lags, T - 1) + 1):
            v += 2 * (1 - l / (lags + 1)) * math.fsum(d[t] * d[t - l] for t in range(l, T)) / T
        v /= T
        out.append(None if v <= 0 else m / math.sqrt(v))
    return out
