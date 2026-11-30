"""Independent oracle for estimated-min-variance, via the Bartlett decomposition and exact fractions.

A Wishart W_N(n, I) matrix is L L' with L lower triangular, L_ii^2 ~ chi2_{n-i+1} (i = 1..N) and L_ij ~ N(0, 1)
below the diagonal, all independent. Taking the vector of ones (after whitening) along the last axis:
- out of sample, w' Sigma w / sigma2_min = L_NN^2 ||row N of L^-1||^2, whose expectation is
  1 + E||M^-1||_F^2 for M the leading (N-1) x (N-1) block of L. The entries of M^-1 satisfy
  (M^-1)_ij = -(1/M_ii) sum_{k=j}^{i-1} M_ik (M^-1)_kj, and row i of M is independent of rows above it, so
  e_ij = E[(M^-1)_ij^2] = E[1/chi2_{n-i+1}] * sum_{k=j}^{i-1} e_kj, with E[1/chi2_m] = 1/(m - 2) (infinite for
  m <= 2). This recursion is evaluated exactly; it never uses the inverse-Wishart mean.
- in sample, w' S w / sigma2_min = L_NN^2 / n, with E[L_NN^2] = n - N + 1 (the chi-square degrees of freedom).
- sigma2_min = 1 / (1' Sigma^-1 1) from the bordered KKT system in exact fractions (no Cholesky).

check(ref) runs a seeded simulation of the whole procedure (draw T returns with a non-trivial covariance,
estimate the mean and the covariance, form the weights, measure their true and in-sample variance) and requires
the reference's ratios within 5 standard errors."""
import math
import random
from fractions import Fraction as F


def _inv_chi2_mean(m):
    return None if m <= 2 else F(1, m - 2)


def _oos(N, n):
    if N == 1:
        return 1.0 if n >= 1 else None
    k = N - 1
    e = {}
    total = F(0)
    for i in range(k):                      # rows 0..k-1 of M; row i has chi2 degrees n - i
        inv = _inv_chi2_mean(n - i)
        if inv is None:
            return None
        e[(i, i)] = inv
        for j in range(i):
            e[(i, j)] = inv * sum(e[(kk, j)] for kk in range(j, i))
        total += sum(e[(i, j)] for j in range(i + 1))
    return float(1 + total)


def covers(test):
    return test["call"] == "in_sample_ratio" or (test["args"][0] if test["call"] != "expected_oos_variance" else len(test["args"][0])) <= 200


def oos_variance_ratio(n_assets, n_obs):
    return _oos(n_assets, n_obs - 1)


def oos_variance_ratio_known_mean(n_assets, n_obs):
    return _oos(n_assets, n_obs)


def in_sample_ratio(n_assets, n_obs):
    n = n_obs - 1
    dof = n - n_assets + 1                  # degrees of freedom of the last Bartlett diagonal entry
    if n < 1 or dof < 1:
        return None
    return float(F(dof, n))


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


def _minor_dets_positive(S):
    n = len(S)
    for k in range(1, n + 1):
        M = [row[:k] for row in S[:k]]
        det = F(1)
        for c in range(k):
            piv = next((r for r in range(c, k) if M[r][c] != 0), None)
            if piv is None:
                return False
            if piv != c:
                M[c], M[piv] = M[piv], M[c]
                det = -det
            det *= M[c][c]
            for r in range(c + 1, k):
                f = M[r][c] / M[c][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
        if det <= 0:
            return False
    return True


def expected_oos_variance(cov, n_obs):
    S = [[_q(v) for v in row] for row in cov]
    if not _minor_dets_positive(S):
        return None
    r = oos_variance_ratio(len(S), n_obs)
    if r is None:
        return None
    n = len(S)
    K = [[2 * S[i][j] for j in range(n)] + [F(1)] for i in range(n)] + [[F(1)] * n + [F(0)]]
    w = _solve(K, [F(0)] * n + [F(1)])[:n]
    s2 = sum(w[i] * S[i][j] * w[j] for i in range(n) for j in range(n))
    return float(s2) * r


def _simulate(rng, Sigma, T, reps, demean):
    N = len(Sigma)
    L = [[0.0] * N for _ in range(N)]
    for i in range(N):
        for j in range(i + 1):
            s = Sigma[i][j] - sum(L[i][k] * L[j][k] for k in range(j))
            L[i][j] = math.sqrt(s) if i == j else s / L[j][j]
    ones = [1.0] * N
    sig_inv_1 = _gauss(Sigma, ones)
    s2min = 1 / sum(sig_inv_1)
    oos, ins = [], []
    for _ in range(reps):
        R = []
        for _ in range(T):
            z = [rng.gauss(0, 1) for _ in range(N)]
            R.append([0.3 + sum(L[i][k] * z[k] for k in range(i + 1)) for i in range(N)])
        m = [sum(r[j] for r in R) / T for j in range(N)] if demean else [0.3] * N
        dof = T - 1 if demean else T
        S = [[sum((r[i] - m[i]) * (r[j] - m[j]) for r in R) / dof for j in range(N)] for i in range(N)]
        u = _gauss(S, ones)
        w = [x / sum(u) for x in u]
        oos.append(sum(w[i] * Sigma[i][j] * w[j] for i in range(N) for j in range(N)) / s2min)
        ins.append(sum(w[i] * S[i][j] * w[j] for i in range(N) for j in range(N)) / s2min)
    return oos, ins


def _gauss(M, b):
    n = len(M)
    G = [M[i][:] + [b[i]] for i in range(n)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(G[r][c]))
        G[c], G[piv] = G[piv], G[c]
        for r in range(c + 1, n):
            f = G[r][c] / G[c][c]
            G[r] = [x - f * y for x, y in zip(G[r], G[c])]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (G[i][n] - sum(G[i][k] * x[k] for k in range(i + 1, n))) / G[i][i]
    return x


def _mean_se(xs):
    m = sum(xs) / len(xs)
    v = sum((x - m) ** 2 for x in xs) / (len(xs) - 1)
    return m, math.sqrt(v / len(xs))


def check(ref):
    rng = random.Random(1952)
    fails = []
    Sigma = [[0.04, 0.012, 0.006, 0.0], [0.012, 0.09, 0.018, 0.009], [0.006, 0.018, 0.0625, 0.01], [0.0, 0.009, 0.01, 0.0225]]
    for N, T, demean in ((4, 12, True), (3, 9, True), (4, 12, False)):
        Sg = [row[:N] for row in Sigma[:N]]
        oos, ins = _simulate(rng, Sg, T, 12000, demean)
        m, se = _mean_se(oos)
        want = ref["oos_variance_ratio"](N, T) if demean else ref["oos_variance_ratio_known_mean"](N, T)
        if abs(m - want) > 5 * se:
            fails.append(f"N={N}, T={T}, demean={demean}: simulated out-of-sample ratio {m:.4f} +- {se:.4f}, reference {want}")
        if demean:
            m, se = _mean_se(ins)
            want = ref["in_sample_ratio"](N, T)
            if abs(m - want) > 5 * se:
                fails.append(f"N={N}, T={T}: simulated in-sample ratio {m:.4f} +- {se:.4f}, reference {want}")
    return fails
