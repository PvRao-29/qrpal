"""Independent oracle for black-litterman, in exact rational arithmetic (fractions.Fraction).

The reference uses the update (Kalman-gain) form with A = P tau S P' + Omega. The oracle uses the information
(precision) form instead, as a generalised least-squares problem:
- Omega positive definite: mean = [(tau S)^-1 + P' Omega^-1 P]^-1 [(tau S)^-1 pi + P' Omega^-1 Q], and the
  posterior covariance is the inverse of the bracket (precisions add).
- Omega = 0 (certain views): minimise (mu - pi)' (tau S)^-1 (mu - pi) subject to P mu = Q, through the KKT
  system [[(tau S)^-1, P'], [P, 0]]; the posterior covariance is the top-left block of the inverse of that KKT
  matrix. A singular KKT matrix (redundant certain views) means None.
- Tilts: solve (delta S) w = mu_BL exactly, then recover L from w - w_mkt = P'L by the normal equations
  (P P') L = P (w - w_mkt), and assert that the residual is exactly zero (the structural claim).
All matrices are inverted exactly by Gauss-Jordan elimination.

check(ref): certain views hold exactly in the posterior (P mu = Q), and the posterior mean does not depend on
how a view is scaled (multiplying a row of P, Q by c and Omega's row and column by c)."""
import math
import random
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _inv(M):
    n = len(M)
    G = [M[i][:] + [F(int(i == j)) for j in range(n)] for i in range(n)]
    for col in range(n):
        piv = next((r for r in range(col, n) if G[r][col] != 0), None)
        if piv is None:
            return None
        G[col], G[piv] = G[piv], G[col]
        inv = 1 / G[col][col]
        G[col] = [x * inv for x in G[col]]
        for r in range(n):
            if r != col and G[r][col] != 0:
                f = G[r][col]
                G[r] = [x - f * y for x, y in zip(G[r], G[col])]
    return [row[n:] for row in G]


def _mv(M, v):
    return [sum(a * b for a, b in zip(row, v)) for row in M]


def _mm(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def _t(A):
    return [list(r) for r in zip(*A)]


def implied_returns(cov, w_mkt, delta):
    S = [[_q(v) for v in row] for row in cov]
    return [float(_q(delta) * x) for x in _mv(S, [_q(v) for v in w_mkt])]


def _posterior(cov, w_mkt, delta, tau, P, Q, omega):
    n, k = len(cov), len(P)
    S = [[_q(v) for v in row] for row in cov]
    pi = [_q(delta) * x for x in _mv(S, [_q(v) for v in w_mkt])]
    prec = _inv([[_q(tau) * v for v in row] for row in S])          # (tau S)^-1
    if k == 0:
        return pi, _inv(prec)
    Pq = [[_q(v) for v in row] for row in P]
    Om = [[_q(v) for v in row] for row in omega]
    Qq = [_q(v) for v in Q]
    if all(v == 0 for row in Om for v in row):
        K = [prec[i] + [Pq[u][i] for u in range(k)] for i in range(n)] + [Pq[u] + [F(0)] * k for u in range(k)]
        Ki = _inv(K)
        if Ki is None:
            return None
        rhs = _mv(prec, pi) + Qq
        sol = _mv(Ki, rhs)
        return sol[:n], [row[:n] for row in Ki[:n]]
    Oi = _inv(Om)
    PtOi = _mm(_t(Pq), Oi)
    B = [[prec[i][j] + sum(PtOi[i][u] * Pq[u][j] for u in range(k)) for j in range(n)] for i in range(n)]
    Bi = _inv(B)
    rhs = [a + b for a, b in zip(_mv(prec, pi), _mv(PtOi, Qq))]
    return _mv(Bi, rhs), Bi


def bl_posterior(cov, w_mkt, delta, tau, P, Q, omega):
    r = _posterior(cov, w_mkt, delta, tau, P, Q, omega)
    return None if r is None else [float(v) for v in r[0]]


def bl_posterior_cov(cov, tau, P, omega):
    n, k = len(cov), len(P)
    r = _posterior(cov, [0] * n, 0, tau, P, [0] * k, omega)
    return None if r is None else [[float(v) for v in row] for row in r[1]]


def view_tilts(cov, w_mkt, delta, tau, P, Q, omega):
    r = _posterior(cov, w_mkt, delta, tau, P, Q, omega)
    if r is None:
        return None
    n, k = len(cov), len(P)
    if k == 0:
        return []
    S = [[_q(delta) * _q(v) for v in row] for row in cov]
    w = _mv(_inv(S), r[0])
    d = [a - _q(b) for a, b in zip(w, w_mkt)]
    Pq = [[_q(v) for v in row] for row in P]
    L = _mv(_inv(_mm(Pq, _t(Pq))), _mv(Pq, d))
    resid = [d[i] - sum(Pq[u][i] * L[u] for u in range(k)) for i in range(n)]
    assert all(x == 0 for x in resid), "w* - w_mkt is not in the span of the view portfolios"
    return [float(v) for v in L]


def check(ref):
    rng = random.Random(17)
    fails = []
    for trial in range(25):
        n, k = rng.randint(2, 6), rng.randint(1, 3)
        A = [[rng.gauss(0, 0.2) for _ in range(n)] for _ in range(n + 2)]
        cov = [[sum(A[a][i] * A[a][j] for a in range(n + 2)) for j in range(n)] for i in range(n)]
        w = [rng.uniform(0, 1) for _ in range(n)]
        P = [[rng.uniform(-1, 1) for _ in range(n)] for _ in range(min(k, n))]
        k = len(P)
        Q = [rng.uniform(-0.05, 0.1) for _ in range(k)]
        mu = ref["bl_posterior"](cov, w, 2.5, 0.05, P, Q, [[0.0] * k for _ in range(k)])
        for u in range(k):
            if abs(sum(P[u][i] * mu[i] for i in range(n)) - Q[u]) > 1e-10:
                fails.append(f"trial {trial}: a certain view does not hold in the posterior")
                break
        om = [[rng.uniform(0.0005, 0.002) if u == v else 0.0 for v in range(k)] for u in range(k)]
        c = rng.uniform(0.5, 4)
        P2 = [[c * x for x in P[0]]] + P[1:]
        Q2 = [c * Q[0]] + Q[1:]
        om2 = [[om[u][v] * (c if u == 0 else 1) * (c if v == 0 else 1) for v in range(k)] for u in range(k)]
        a = ref["bl_posterior"](cov, w, 2.5, 0.05, P, Q, om)
        b = ref["bl_posterior"](cov, w, 2.5, 0.05, P2, Q2, om2)
        if not all(math.isclose(x, y, rel_tol=1e-9, abs_tol=1e-12) for x, y in zip(a, b)):
            fails.append(f"trial {trial}: rescaling a view changes the posterior")
    return fails
