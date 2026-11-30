"""Rebalancing with an L1 turnover penalty: soft thresholding, and coordinate descent for a full covariance.

Maximise mu'w - (g/2) w'Sw - lam * sum_i |w_i - w0_i|  (no budget constraint; cash absorbs the rest).
Equivalently minimise h(w) = (g/2) w'Sw - mu'w + lam ||w - w0||_1, strictly convex for S positive definite.

Optimality (subgradient): r_i = mu_i - g (S w)_i must equal lam * sign(w_i - w0_i) where w_i != w0_i, and lie in
[-lam, lam] where w_i = w0_i. So w0 itself is optimal iff max_i |mu_i - g (S w0)_i| <= lam: that maximum is the
no-trade threshold (the lasso's lambda_max).

One coordinate, the others fixed: minimise (g S_ii / 2) w_i^2 - c_i w_i + lam |w_i - w0_i| with
c_i = mu_i - g sum_{j != i} S_ij w_j. With t_i = c_i / (g S_ii) (the frictionless position given the others):

    w_i = w0_i + soft(t_i - w0_i, lam / (g S_ii)),   soft(z, a) = sign(z) max(|z| - a, 0).

With a diagonal S the coordinates decouple and one pass is exact. In general, cycle until nothing moves
(coordinate descent converges for a smooth convex term plus a separable non-smooth one). The final answer is
polished by solving the linear optimality conditions on the pattern of moved coordinates found by the descent,
and kept if it satisfies every condition.

Each sweep costs O(n^2); the polish is O(n^3).
"""


def _soft(z, a):
    return z - a if z > a else (z + a if z < -a else 0.0)


def rebalance_diagonal(w0, mu, variances, gamma, lam):
    out = []
    for x, m, v in zip(w0, mu, variances):
        t = m / (gamma * v)
        out.append(x + _soft(t - x, lam / (gamma * v)))
    return out


def no_trade_threshold(w0, mu, cov, gamma):
    n = len(w0)
    return max(abs(mu[i] - gamma * sum(cov[i][j] * w0[j] for j in range(n))) for i in range(n))


def _solve(M, b):
    n = len(M)
    G = [list(M[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(G[r][c]))
        G[c], G[p] = G[p], G[c]
        for r in range(c + 1, n):
            f = G[r][c] / G[c][c]
            for k in range(c, n + 1):
                G[r][k] -= f * G[c][k]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (G[i][n] - sum(G[i][k] * x[k] for k in range(i + 1, n))) / G[i][i]
    return x


def rebalance_l1(w0, mu, cov, gamma, lam):
    n = len(w0)
    w = list(w0)
    scale = max(abs(v) for v in w0 + [1.0])
    for _ in range(100000):
        move = 0.0
        for i in range(n):
            c = mu[i] - gamma * sum(cov[i][j] * w[j] for j in range(n) if j != i)
            a = gamma * cov[i][i]
            new = w0[i] + _soft(c / a - w0[i], lam / a)
            move = max(move, abs(new - w[i]))
            w[i] = new
        if move <= 1e-15 * scale:
            break
    # polish on the sign pattern found: moved coordinates satisfy g (S w)_i = mu_i - lam s_i
    s = [0 if w[i] == w0[i] else (1 if w[i] > w0[i] else -1) for i in range(n)]
    M = [i for i in range(n) if s[i]]
    if M:
        A = [[gamma * cov[i][j] for j in M] for i in M]
        b = [mu[i] - lam * s[i] - gamma * sum(cov[i][j] * w0[j] for j in range(n) if not s[j]) for i in M]
        x = _solve(A, b)
        cand = list(w0)
        for k, i in enumerate(M):
            cand[i] = x[k]
        ok = all((cand[i] - w0[i]) * s[i] >= 0 for i in M)
        r = [mu[i] - gamma * sum(cov[i][j] * cand[j] for j in range(n)) for i in range(n)]
        ok = ok and all(abs(r[i]) <= lam * (1 + 1e-9) + 1e-15 for i in range(n) if not s[i])
        if ok:
            w = cand
    return w
