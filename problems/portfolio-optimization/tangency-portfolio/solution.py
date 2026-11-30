"""Tangency portfolio, maximum Sharpe ratio and the capital market line.

With excess returns e = mu - rf 1, the Sharpe ratio of a portfolio of risky assets w (the rest in cash) is
e'w / sqrt(w' S w). It is invariant to scaling w by c > 0. By Cauchy-Schwarz in the S inner product,
e'w = (S^-1 e)' S w <= sqrt(e' S^-1 e) sqrt(w' S w), with equality iff w is a positive multiple of S^-1 e. So the
maximum Sharpe ratio is sqrt(H), H = e' S^-1 e, attained by any positive multiple of S^-1 e.
The tangency portfolio is that direction scaled to sum to 1: w_T = S^-1 e / (1' S^-1 e). If 1' S^-1 e < 0 the
scaling is by a negative number: w_T is then the fully invested portfolio with the *lowest* Sharpe, -sqrt(H)
(the lower branch of the frontier); the best position is short w_T and long cash.

Capital market line: maximise rf + w'e - (gamma/2) w' S w over w (the cash weight 1 - 1'w is free):
w = S^-1 e / gamma, a fixed multiple of the tangency direction (two-fund separation with cash).

Cholesky factorisation S = L L', then two triangular solves. Time O(n^3), space O(n^2).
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


def tangency(mu, cov, rf):
    L = _cholesky(cov)
    e = [m - rf for m in mu]
    if L is None or all(abs(x) <= 1e-12 for x in e):
        return None
    z = _solve(L, e)                                   # S^-1 e
    H = sum(a * b for a, b in zip(e, z))
    s = sum(z)
    out = {"weights": None, "sharpe": None, "max_sharpe": math.sqrt(H)}
    if abs(s) > 1e-9 * sum(abs(v) for v in z):
        out["weights"] = [v / s for v in z]
        out["sharpe"] = math.copysign(math.sqrt(H), s)
    return out


def cml_allocation(mu, cov, rf, risk_aversion):
    L = _cholesky(cov)
    if L is None:
        return None
    e = [m - rf for m in mu]
    z = _solve(L, e)
    w = [v / risk_aversion for v in z]
    H = sum(a * b for a, b in zip(e, z))
    return {"risky": w, "cash": 1.0 - sum(w), "mean": rf + H / risk_aversion, "vol": math.sqrt(H) / risk_aversion}
