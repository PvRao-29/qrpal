"""Long-only mean-variance by a primal active-set method, with the KKT multipliers.

Maximise mu'w - (g/2) w'Sw subject to 1'w = 1, w >= 0 (S positive definite, g > 0): a strictly concave
quadratic programme with a unique solution. KKT: mu - g S w - l 1 + v = 0, v >= 0, w >= 0, v_i w_i = 0.
So l = mu_i - g (S w)_i for every held asset (the marginal utility of a unit of budget) and
v_i = l - mu_i + g (S w)_i >= 0 for every asset held at zero.

Active-set iteration. Keep a working set Z of assets pinned at zero; F = the others.
1. Minimiser on the face: solve [g S_FF 1; 1' 0][x_F; l] = [mu_F; 1] (x_Z = 0).
2. If x is feasible (x_F >= 0): it is the optimum on the face. Compute v_Z. If all v_Z >= 0, done (KKT holds).
   Otherwise free the asset with the most negative v (ties: lowest index) and repeat.
3. If not: move from the current point w towards x until the first free weight hits zero (ratio test; ties:
   lowest index), pin that asset, and repeat from the new point.
Start at the vertex w = e_k, k = argmax mu (feasible). The objective strictly improves at every step that moves
and no working set repeats, so it terminates (finitely many working sets).

Each step solves a bordered system: O(n^3); at most a few multiples of n steps in practice. Space O(n^2).
"""


def _solve(M, b):
    n = len(M)
    G = [list(M[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(G[r][c]))
        G[c], G[p] = G[p], G[c]
        for r in range(c + 1, n):
            f = G[r][c] / G[c][c]
            if f:
                for k in range(c, n + 1):
                    G[r][k] -= f * G[c][k]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (G[i][n] - sum(G[i][k] * x[k] for k in range(i + 1, n))) / G[i][i]
    return x


def _face_min(mu, cov, g, free):
    k = len(free)
    M = [[g * cov[i][j] for j in free] + [1.0] for i in free] + [[1.0] * k + [0.0]]
    sol = _solve(M, [mu[i] for i in free] + [1.0])
    x = [0.0] * len(mu)
    for idx, i in enumerate(free):
        x[i] = sol[idx]
    return x, sol[k]


def _solve_qp(mu, cov, g):
    n = len(mu)
    k0 = max(range(n), key=lambda i: (mu[i], -i))
    w = [0.0] * n
    w[k0] = 1.0
    zero = set(range(n)) - {k0}
    scale = max(abs(m) for m in mu) + g * max(cov[i][i] for i in range(n))
    for _ in range(50 * n + 50):
        free = [i for i in range(n) if i not in zero]
        x, lam = _face_min(mu, cov, g, free)
        if all(x[i] >= 0 for i in free):
            w = x
            Sw = [sum(cov[i][j] * w[j] for j in range(n)) for i in range(n)]
            v = {i: lam - mu[i] + g * Sw[i] for i in zero}
            worst = min(sorted(zero), key=lambda i: v[i], default=None)
            if worst is None or v[worst] >= -1e-13 * scale:
                return w, lam
            zero.discard(worst)
            continue
        step, block = 1.0, None
        for i in free:
            d = x[i] - w[i]
            if d < 0 and -w[i] / d < step:
                step, block = -w[i] / d, i
        w = [w[i] + step * (x[i] - w[i]) for i in range(n)]
        w[block] = 0.0
        zero.add(block)
    raise RuntimeError("active set did not terminate")


def long_only_weights(mu, cov, risk_aversion):
    w, _ = _solve_qp(mu, cov, risk_aversion)
    return [max(v, 0.0) for v in w]


def kkt_multipliers(mu, cov, risk_aversion):
    w, lam = _solve_qp(mu, cov, risk_aversion)
    n = len(mu)
    Sw = [sum(cov[i][j] * w[j] for j in range(n)) for i in range(n)]
    held = [i for i in range(n) if w[i] > 0]
    lam = sum(mu[i] - risk_aversion * Sw[i] for i in held) / len(held)
    bounds = [0.0 if w[i] > 0 else max(lam - mu[i] + risk_aversion * Sw[i], 0.0) for i in range(n)]
    return {"budget": lam, "bounds": bounds}
