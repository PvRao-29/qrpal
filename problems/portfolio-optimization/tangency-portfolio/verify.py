"""Independent oracle for tangency-portfolio, in exact rational arithmetic (fractions.Fraction).

The reference solves S z = mu - rf 1 by Cholesky in floats. The oracle never forms the excess returns: it solves
S x = mu and S y = 1 exactly by Gauss-Jordan elimination, builds the frontier constants a = 1'y, b = 1'x,
c = mu'x, and uses H = c - 2 b rf + a rf^2 for the squared maximum Sharpe ratio and x - rf y for the tangency
direction. Positive definiteness is decided by the signs of the exact leading principal minors. Only the final
square roots are taken in floats.

check(ref) verifies the optimality claim directly: the Sharpe ratio of the returned weights equals sharpe, and no
random portfolio (or perturbation of the optimum) has a Sharpe ratio above max_sharpe."""
import math
import random
from fractions import Fraction as F


def _q(x):
    return F(x)


def _pd(S):
    n = len(S)
    M = [row[:] for row in S]
    for c in range(n):
        if M[c][c] <= 0:
            return False
        for r in range(c + 1, n):
            f = M[r][c] / M[c][c]
            M[r] = [a - f * b for a, b in zip(M[r], M[c])]
    return True


def _solve(M, b):
    n = len(M)
    G = [M[i][:] + [b[i]] for i in range(n)]
    for col in range(n):
        piv = next(r for r in range(col, n) if G[r][col] != 0)
        G[col], G[piv] = G[piv], G[col]
        inv = 1 / G[col][col]
        G[col] = [x * inv for x in G[col]]
        for r in range(n):
            if r != col and G[r][col] != 0:
                f = G[r][col]
                G[r] = [x - f * y for x, y in zip(G[r], G[col])]
    return [G[i][n] for i in range(n)]


def _consts(mu, cov):
    S = [[_q(v) for v in row] for row in cov]
    if not _pd(S):
        return None
    m = [_q(v) for v in mu]
    n = len(m)
    x, y = _solve(S, m), _solve(S, [F(1)] * n)
    return m, x, y, sum(y), sum(x), sum(a * b for a, b in zip(m, x))


def tangency(mu, cov, rf):
    k = _consts(mu, cov)
    if k is None or all(abs(_q(v) - _q(rf)) <= F(1e-12) for v in mu):
        return None
    m, x, y, a, b, c = k
    r = _q(rf)
    H = c - 2 * b * r + a * r * r
    z = [xi - r * yi for xi, yi in zip(x, y)]
    s = b - a * r                           # 1' S^-1 e
    out = {"weights": None, "sharpe": None, "max_sharpe": math.sqrt(H)}
    if abs(s) > F(1e-9) * sum(abs(v) for v in z):
        out["weights"] = [float(v / s) for v in z]
        out["sharpe"] = math.sqrt(H) * (1 if s > 0 else -1)
    return out


def cml_allocation(mu, cov, rf, risk_aversion):
    k = _consts(mu, cov)
    if k is None:
        return None
    m, x, y, a, b, c = k
    r, g = _q(rf), _q(risk_aversion)
    w = [(xi - r * yi) / g for xi, yi in zip(x, y)]
    H = c - 2 * b * r + a * r * r
    return {"risky": [float(v) for v in w], "cash": float(1 - sum(w)), "mean": float(r + H / g),
            "vol": math.sqrt(H) / float(g)}


def _sharpe(w, mu, cov, rf):
    n = len(w)
    num = sum(w[i] * (mu[i] - rf) for i in range(n))
    den = math.sqrt(sum(w[i] * cov[i][j] * w[j] for i in range(n) for j in range(n)))
    return num / den


def check(ref):
    rng = random.Random(11)
    fails = []
    for trial in range(30):
        n = rng.randint(1, 6)
        A = [[rng.gauss(0, 0.2) for _ in range(n)] for _ in range(n + 3)]
        cov = [[sum(A[k][i] * A[k][j] for k in range(n + 3)) for j in range(n)] for i in range(n)]
        mu = [rng.uniform(-0.05, 0.15) for _ in range(n)]
        rf = rng.uniform(-0.01, 0.05)
        r = ref["tangency"](mu, cov, rf)
        if r is None:
            fails.append(f"trial {trial}: None")
            continue
        if r["weights"] is not None:
            if not math.isclose(_sharpe(r["weights"], mu, cov, rf), r["sharpe"], rel_tol=1e-8, abs_tol=1e-12):
                fails.append(f"trial {trial}: the weights do not have the reported Sharpe ratio")
            best = [x * (1 if r["sharpe"] > 0 else -1) for x in r["weights"]]
            for _ in range(20):
                p = [b + rng.gauss(0, 0.05) for b in best]
                if _sharpe(p, mu, cov, rf) > r["max_sharpe"] * (1 + 1e-12):
                    fails.append(f"trial {trial}: a perturbed portfolio beats max_sharpe")
                    break
        for _ in range(50):
            p = [rng.gauss(0, 1) for _ in range(n)]
            if _sharpe(p, mu, cov, rf) > r["max_sharpe"] * (1 + 1e-12):
                fails.append(f"trial {trial}: a random portfolio beats max_sharpe")
                break
    return fails
