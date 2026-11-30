"""The mean-variance frontier in closed form, and the two-fund theorem.

Minimise w' S w subject to 1'w = 1 and mu'w = m. The Lagrangian condition is S w = l1 1 + l2 mu, so every
frontier portfolio is a combination of S^-1 1 and S^-1 mu. With a = 1'S^-1 1, b = 1'S^-1 mu, c = mu'S^-1 mu and
d = a c - b^2 (> 0 unless mu is constant), the two constraints give l1 = (c - b m)/d, l2 = (a m - b)/d, so

    w(m) = g + h m,   g = (c S^-1 1 - b S^-1 mu)/d,   h = (a S^-1 mu - b S^-1 1)/d.

The frontier is a line in weight space, so any two distinct frontier portfolios span it (two-fund theorem).
Covariance of two frontier portfolios: w(m1)' S w(m2) = l1(m2) + l2(m2) m1 = (a m1 m2 - b (m1 + m2) + c)/d, and the
frontier variance is the hyperbola (a m^2 - 2 b m + c)/d, with vertex (mean b/a, variance 1/a).
Zero-beta partner of m: solve (a m mz - b (m + mz) + c) = 0, mz = (b m - c)/(a m - b); none at the vertex m = b/a.

Numerics: d = a c - b^2 cancels badly when the means are nearly equal. Centre them on the vertex mean
m0 = b/a first: with mt = mu - m0 1, ct = mt' S^-1 mt = c - b^2/a = d/a exactly, and everything is written in
centred form: variance 1/a + (m - m0)^2/ct, covariance 1/a + (m1 - m0)(m2 - m0)/ct, w(m) = w_gmv + (m - m0) h with
h = S^-1 mt / ct, and mz = m0 - ct / (a (m - m0)).

Three Cholesky solves. Time O(n^3), space O(n^2).
"""
import math


def _cholesky(S):
    n = len(S)
    top = max(S[i][i] for i in range(n))
    if top <= 0:
        return None
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = S[i][j] - sum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                if s <= 1e-10 * top:
                    return None
                L[i][i] = math.sqrt(s)
            else:
                L[i][j] = s / L[j][j]
    return L


def _solve(L, b):
    n = len(L)
    y = [0.0] * n
    for i in range(n):
        y[i] = (b[i] - sum(L[i][k] * y[k] for k in range(i))) / L[i][i]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - sum(L[k][i] * x[k] for k in range(i + 1, n))) / L[i][i]
    return x


def _parts(mu, cov):
    L = _cholesky(cov)
    if L is None:
        return None
    n = len(mu)
    y = _solve(L, [1.0] * n)                  # S^-1 1
    x = _solve(L, mu)                         # S^-1 mu
    a, b, c = sum(y), sum(x), sum(m * v for m, v in zip(mu, x))
    m0 = b / a
    mt = [m - m0 for m in mu]
    z = _solve(L, mt)                         # S^-1 (mu - m0 1)
    ct = sum(p * q for p, q in zip(mt, z))    # = d / a, without cancellation
    return {"y": y, "z": z, "a": a, "b": b, "c": c, "m0": m0, "ct": ct}


def _frontier(mu, cov):
    if max(mu) - min(mu) < 1e-12:
        return None
    return _parts(mu, cov)


def frontier_constants(mu, cov):
    p = _parts(mu, cov)
    if p is None:
        return None
    return [p["a"], p["b"], p["c"], p["a"] * p["ct"]]


def frontier_line(mu, cov):
    p = _frontier(mu, cov)
    if p is None:
        return None
    h = [v / p["ct"] for v in p["z"]]
    g = [yi / p["a"] - p["m0"] * hi for yi, hi in zip(p["y"], h)]
    return {"g": g, "h": h}


def frontier_variance(mu, cov, target):
    p = _frontier(mu, cov)
    if p is None:
        return None
    return 1 / p["a"] + (target - p["m0"]) ** 2 / p["ct"]


def frontier_covariance(mu, cov, m1, m2):
    p = _frontier(mu, cov)
    if p is None:
        return None
    return 1 / p["a"] + (m1 - p["m0"]) * (m2 - p["m0"]) / p["ct"]


def zero_beta_mean(mu, cov, m):
    p = _frontier(mu, cov)
    if p is None:
        return None
    dm = m - p["m0"]
    if abs(dm) <= 1e-9 * (abs(m) + abs(p["m0"])):
        return None
    return p["m0"] - p["ct"] / (p["a"] * dm)
