"""Minimum-CVaR long-only portfolio on given scenarios, by the Rockafellar-Uryasev linear programme and a
tableau simplex method.

Scenarios s = 1..S, equally likely, returns R_s (a row), loss L_s(w) = -R_s.w. With k = (1 - beta) S,
CVaR_beta(w) = min_z  z + (1/k) sum_s max(L_s(w) - z, 0) (Rockafellar-Uryasev). At the minimising z (the VaR)
this is the average of the k largest losses, counted fractionally: the floor(k) largest in full and the next
one with weight k - floor(k), all divided by k. Jointly convex and piecewise linear in (w, z),
so min over w is an LP:

    minimise  z + (1/k) sum_s u_s   s.t.  u_s >= L_s(w) - z,  u_s >= 0,  w >= 0,  1'w = 1  [, mean(w) >= target].

Standard form with an obvious feasible basis: eliminate the asset p with the largest mean (w_p = 1 - sum of
the others; then w = e_p is feasible even with a target, which is infeasible iff target > mean_p), and write
z = K - y with y >= 0 for K = 1 + max(0, max loss of any asset), so that every right-hand side is >= 0:

    sum_{i != p} w_i <= 1
    -sum_{i != p} (R_si - R_sp) w_i + y - u_s <= K + R_sp            (one row per scenario)
    -sum_{i != p} (mu_i - mu_p) w_i <= mu_p - target                  (only with a target)

minimise -y + (1/k) sum u. Slack variables give the starting basis; Bland's rule (smallest index enters, ties in
the ratio test leave by smallest index) prevents cycling. At the end the basic solution is recomputed from the
original data with the final basis (one dense solve), and the CVaR is evaluated from the weights directly.

Size: about S + 2 rows and n + 2S + 2 columns; each pivot is O(S (n + S)). Simplex typically needs O(S + n)
pivots, so O(S^2 (S + n)) in practice.
"""
import math


def portfolio_cvar(weights, returns, beta):
    S = len(returns)
    losses = sorted((-sum(r[i] * weights[i] for i in range(len(weights))) for r in returns), reverse=True)
    k = (1 - beta) * S
    full = min(int(math.floor(k)), S)
    total = sum(losses[:full])
    if full < S and k > full:
        total += (k - full) * losses[full]
    return total / k


def _simplex(A, b, c):
    """min c'x s.t. A x <= b, x >= 0 with b >= 0. Returns x (original variables only)."""
    m, n = len(A), len(A[0])
    T = [A[i][:] + [1.0 if j == i else 0.0 for j in range(m)] + [b[i]] for i in range(m)]
    cost = c[:] + [0.0] * m
    basis = [n + i for i in range(m)]
    tol = 1e-12
    for _ in range(50000):
        # reduced costs r_j = c_j - c_B' B^-1 a_j, read from the current tableau
        cb = [cost[v] for v in basis]
        enter = None
        for j in range(n + m):
            if j in basis:
                continue
            r = cost[j] - sum(cb[i] * T[i][j] for i in range(m))
            if r < -tol:
                enter = j
                break
        if enter is None:
            break
        best, leave = None, None
        for i in range(m):
            if T[i][enter] > tol:
                ratio = T[i][-1] / T[i][enter]
                if best is None or ratio < best - 1e-15 or (abs(ratio - best) <= 1e-15 and basis[i] < basis[leave]):
                    best, leave = ratio, i
        if leave is None:
            raise ValueError("unbounded")
        piv = T[leave][enter]
        T[leave] = [v / piv for v in T[leave]]
        for i in range(m):
            if i != leave and T[i][enter] != 0.0:
                f = T[i][enter]
                T[i] = [a - f * q for a, q in zip(T[i], T[leave])]
        basis[leave] = enter
    # recompute the basic solution from the original data: B x_B = b
    full = [A[i][:] + [1.0 if j == i else 0.0 for j in range(m)] for i in range(m)]
    B = [[full[i][v] for v in basis] for i in range(m)]
    xb = _dense_solve(B, b)
    x = [0.0] * (n + m)
    for v, val in zip(basis, xb):
        x[v] = val
    return x[:n]


def _dense_solve(M, rhs):
    n = len(M)
    G = [M[i][:] + [rhs[i]] for i in range(n)]
    for col in range(n):
        p = max(range(col, n), key=lambda r: abs(G[r][col]))
        G[col], G[p] = G[p], G[col]
        for r in range(col + 1, n):
            f = G[r][col] / G[col][col]
            if f:
                for k in range(col, n + 1):
                    G[r][k] -= f * G[col][k]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (G[i][n] - sum(G[i][k] * x[k] for k in range(i + 1, n))) / G[i][i]
    return x


def _solve(returns, beta, target):
    S, n = len(returns), len(returns[0])
    mu = [sum(r[i] for r in returns) / S for i in range(n)]
    p = max(range(n), key=lambda i: (mu[i], -i))
    if target is not None and target > mu[p]:
        return None
    others = [i for i in range(n) if i != p]
    k = (1 - beta) * S
    K = 1.0 + max(0.0, max(-v for r in returns for v in r))
    nv = len(others) + 1 + S                      # w (others), y, u_1..u_S
    A, b = [], []
    A.append([1.0] * len(others) + [0.0] * (1 + S))
    b.append(1.0)
    for s, r in enumerate(returns):
        row = [-(r[i] - r[p]) for i in others] + [1.0] + [(-1.0 if t == s else 0.0) for t in range(S)]
        A.append(row)
        b.append(K + r[p])
    if target is not None:
        A.append([-(mu[i] - mu[p]) for i in others] + [0.0] * (1 + S))
        b.append(mu[p] - target)
    c = [0.0] * len(others) + [-1.0] + [1.0 / k] * S
    x = _simplex(A, b, c)
    w = [0.0] * n
    for idx, i in enumerate(others):
        w[i] = max(x[idx], 0.0)
    w[p] = max(1.0 - sum(w[i] for i in others), 0.0)
    return {"cvar": portfolio_cvar(w, returns, beta), "weights": w}


def min_cvar(returns, beta):
    return _solve(returns, beta, None)


def min_cvar_target(returns, beta, target):
    return _solve(returns, beta, target)
