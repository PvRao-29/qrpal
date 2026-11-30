"""Independent oracle for long-only-active-set: enumeration of supports in exact rational arithmetic.

For every non-empty subset F of assets (2^n - 1 of them, n <= 8), solve the equality-constrained problem on F
exactly with fractions.Fraction (inputs read as the decimals they were written as):
[g S_FF 1; 1' 0][x_F; l] = [mu_F; 1], x = 0 off F. Keep the subsets whose solution satisfies every KKT
condition exactly: x_F >= 0 and v_i = l - mu_i + g (S x)_i >= 0 off F. For a strictly concave problem the KKT
point is unique, so every surviving subset gives the same (x, l); the oracle asserts that, then reports x, l and
v. No path is followed and no step is taken.

check(ref) re-verifies KKT on random problems against the reference's own output, and checks that the
reference's weights are never worse than clipping the unconstrained solution and renormalising."""
import itertools
import random
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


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


def _kkt(mu, cov, g):
    n = len(mu)
    m = [_q(v) for v in mu]
    S = [[_q(v) for v in row] for row in cov]
    g = _q(g)
    found = []
    for k in range(1, n + 1):
        for Fs in itertools.combinations(range(n), k):
            M = [[g * S[i][j] for j in Fs] + [F(1)] for i in Fs] + [[F(1)] * k + [F(0)]]
            sol = _solve(M, [m[i] for i in Fs] + [F(1)])
            if any(v < 0 for v in sol[:k]):
                continue
            x = [F(0)] * n
            for idx, i in enumerate(Fs):
                x[i] = sol[idx]
            lam = sol[k]
            Sx = [sum(S[i][j] * x[j] for j in range(n)) for i in range(n)]
            v = [lam - m[i] + g * Sx[i] for i in range(n)]
            if all(v[i] >= 0 for i in range(n) if i not in Fs):
                found.append((x, lam, [F(0) if x[i] > 0 else v[i] for i in range(n)]))
    assert found, "no KKT point"
    assert all(f[0] == found[0][0] and f[1] == found[0][1] for f in found), "KKT point not unique"
    return found[0]


def long_only_weights(mu, cov, risk_aversion):
    return [float(v) for v in _kkt(mu, cov, risk_aversion)[0]]


def kkt_multipliers(mu, cov, risk_aversion):
    x, lam, v = _kkt(mu, cov, risk_aversion)
    return {"budget": float(lam), "bounds": [float(a) for a in v]}


def _util(mu, cov, g, w):
    n = len(w)
    return sum(m * x for m, x in zip(mu, w)) - g / 2 * sum(w[i] * cov[i][j] * w[j] for i in range(n) for j in range(n))


def check(ref):
    rng = random.Random(6)
    fails = []
    for trial in range(40):
        n = rng.randint(2, 8)
        A = [[rng.gauss(0, 0.2) for _ in range(n)] for _ in range(n + 2)]
        cov = [[sum(A[k][i] * A[k][j] for k in range(n + 2)) for j in range(n)] for i in range(n)]
        mu = [rng.uniform(-0.05, 0.15) for _ in range(n)]
        g = rng.choice([0.1, 1.0, 3.0, 10.0])
        w = ref["long_only_weights"](mu, cov, g)
        kk = ref["kkt_multipliers"](mu, cov, g)
        Sw = [sum(cov[i][j] * w[j] for j in range(n)) for i in range(n)]
        if min(w) < 0 or abs(sum(w) - 1) > 1e-12:
            fails.append(f"trial {trial}: infeasible weights")
        for i in range(n):
            r = mu[i] - g * Sw[i] - kk["budget"] + kk["bounds"][i]
            if abs(r) > 1e-10 or kk["bounds"][i] < -1e-12 or abs(kk["bounds"][i] * w[i]) > 1e-12:
                fails.append(f"trial {trial}: KKT fails at asset {i} (residual {r})")
                break
        # clipping the unconstrained (budget-only) optimum is feasible but must not do better
        free = _kkt_free(mu, cov, g)
        clip = [max(v, 0.0) for v in free]
        if sum(clip) > 0:
            clip = [v / sum(clip) for v in clip]
            if _util(mu, cov, g, clip) > _util(mu, cov, g, w) + 1e-12:
                fails.append(f"trial {trial}: clipping beats the reference")
    return fails


def _kkt_free(mu, cov, g):
    n = len(mu)
    M = [[F(g) * F(cov[i][j]) for j in range(n)] + [F(1)] for i in range(n)] + [[F(1)] * n + [F(0)]]
    return [float(v) for v in _solve(M, [F(m) for m in mu] + [F(1)])[:n]]
