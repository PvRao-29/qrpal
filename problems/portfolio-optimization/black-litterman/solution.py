"""Black-Litterman: equilibrium returns blended with views by Bayes' rule.

Prior: the mean mu ~ N(pi, tau S) with pi = delta S w_mkt (the returns that make the market portfolio optimal
for a mean-variance investor with risk aversion delta). Views: P mu = Q + eps, eps ~ N(0, Omega). The posterior
of mu is normal with

    mean  pi + tau S P' A^-1 (Q - P pi),        A = P tau S P' + Omega (k x k),
    cov   M = tau S - tau S P' A^-1 P tau S.

This "update" form (the Kalman-gain form) needs only A to be invertible, so it also covers exact views
(Omega = 0) and works with no views at all (k = 0: the posterior is the prior). It is algebraically equal to the
precision form [(tau S)^-1 + P' Omega^-1 P]^-1 [(tau S)^-1 pi + P' Omega^-1 Q] by the Woodbury identity.

Optimal weights against S: w = (delta S)^-1 mu_BL = w_mkt + P' L with L = (tau / delta) A^-1 (Q - P pi): the
investor holds the market plus a combination of the view portfolios, one tilt per view.

Time O(n^2 k + k^3) after O(n^2) for pi; space O(n k).
"""
import math


def _chol(A):
    k = len(A)
    top = max(A[i][i] for i in range(k))
    if top <= 0:
        return None
    L = [[0.0] * k for _ in range(k)]
    for i in range(k):
        for j in range(i + 1):
            s = A[i][j] - sum(L[i][m] * L[j][m] for m in range(j))
            if i == j:
                if s <= 1e-10 * top:
                    return None
                L[i][i] = math.sqrt(s)
            else:
                L[i][j] = s / L[j][j]
    return L


def _csolve(L, b):
    k = len(L)
    y = [0.0] * k
    for i in range(k):
        y[i] = (b[i] - sum(L[i][m] * y[m] for m in range(i))) / L[i][i]
    x = [0.0] * k
    for i in range(k - 1, -1, -1):
        x[i] = (y[i] - sum(L[m][i] * x[m] for m in range(i + 1, k))) / L[i][i]
    return x


def implied_returns(cov, w_mkt, delta):
    n = len(cov)
    return [delta * sum(cov[i][j] * w_mkt[j] for j in range(n)) for i in range(n)]


def _setup(cov, w_mkt, delta, tau, P, Q, omega):
    n, k = len(cov), len(P)
    pi = implied_returns(cov, w_mkt, delta)
    SPt = [[tau * sum(cov[i][j] * P[v][j] for j in range(n)) for v in range(k)] for i in range(n)]   # tau S P'
    A = [[sum(P[u][i] * SPt[i][v] for i in range(n)) + omega[u][v] for v in range(k)] for u in range(k)]
    L = _chol(A) if k else []
    return pi, SPt, L


def bl_posterior(cov, w_mkt, delta, tau, P, Q, omega):
    pi, SPt, L = _setup(cov, w_mkt, delta, tau, P, Q, omega)
    if L is None:
        return None
    n, k = len(cov), len(P)
    if k == 0:
        return pi
    r = [Q[u] - sum(P[u][i] * pi[i] for i in range(n)) for u in range(k)]
    x = _csolve(L, r)
    return [pi[i] + sum(SPt[i][v] * x[v] for v in range(k)) for i in range(n)]


def bl_posterior_cov(cov, tau, P, omega):
    n, k = len(cov), len(P)
    pi, SPt, L = _setup(cov, [0.0] * n, 0.0, tau, P, [0.0] * k, omega)
    if L is None:
        return None
    M = [[tau * cov[i][j] for j in range(n)] for i in range(n)]
    for j in range(n):
        x = _csolve(L, [SPt[j][v] for v in range(k)]) if k else []
        for i in range(n):
            M[i][j] -= sum(SPt[i][v] * x[v] for v in range(k))
    return M


def view_tilts(cov, w_mkt, delta, tau, P, Q, omega):
    pi, SPt, L = _setup(cov, w_mkt, delta, tau, P, Q, omega)
    if L is None:
        return None
    n, k = len(cov), len(P)
    r = [Q[u] - sum(P[u][i] * pi[i] for i in range(n)) for u in range(k)]
    return [tau / delta * v for v in _csolve(L, r)] if k else []
