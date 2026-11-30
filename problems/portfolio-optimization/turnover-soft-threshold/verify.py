"""Independent oracle for turnover-soft-threshold: enumeration of trade directions in exact arithmetic.

The optimum is characterised by a sign pattern s in {-1, 0, +1}^n (sell, hold, buy). For a pattern, the held
coordinates stay at w0 and the traded ones solve the linear optimality conditions
g (S w)_i = mu_i - lam s_i exactly (fractions.Fraction, inputs read as the decimals they were written as).
The pattern is right iff the traded coordinates moved in their stated direction (weakly) and every held
coordinate has |mu_i - g (S w)_i| <= lam. The oracle tries all 3^n patterns (n <= 6) and asserts that all
consistent ones give the same weights (strict convexity). No iteration and no thresholding formula.

The diagonal case goes through the same enumeration with S = diag(variances), one coordinate at a time
(3 patterns each). The no-trade threshold is found as the boundary of the set of lam for which the enumeration
returns w0 unchanged, by exact bisection on lam to 60 bits.

check(ref) runs the reference on random problems and verifies the subgradient conditions directly."""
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


def _enum(w0, mu, S, g, lam):
    n = len(w0)
    found = []
    for s in itertools.product((0, 1, -1), repeat=n):
        M = [i for i in range(n) if s[i]]
        w = list(w0)
        if M:
            A = [[g * S[i][j] for j in M] for i in M]
            b = [mu[i] - lam * s[i] - g * sum(S[i][j] * w0[j] for j in range(n) if not s[j]) for i in M]
            for k, v in zip(M, _solve(A, b)):
                w[k] = v
        if any((w[i] - w0[i]) * s[i] < 0 for i in M):
            continue
        r = [mu[i] - g * sum(S[i][j] * w[j] for j in range(n)) for i in range(n)]
        if all(abs(r[i]) <= lam for i in range(n) if not s[i]):
            found.append(w)
    assert found and all(f == found[0] for f in found), "optimum not unique or not found"
    return found[0]


def rebalance_l1(w0, mu, cov, gamma, lam):
    S = [[_q(v) for v in row] for row in cov]
    return [float(v) for v in _enum([_q(v) for v in w0], [_q(v) for v in mu], S, _q(gamma), _q(lam))]


def rebalance_diagonal(w0, mu, variances, gamma, lam):
    return [float(_enum([_q(x)], [_q(m)], [[_q(v)]], _q(gamma), _q(lam))[0]) for x, m, v in zip(w0, mu, variances)]


def no_trade_threshold(w0, mu, cov, gamma):
    S = [[_q(v) for v in row] for row in cov]
    W, M, g = [_q(v) for v in w0], [_q(v) for v in mu], _q(gamma)
    n = len(W)
    def stays(lam):
        # w0 is optimal iff the pattern "hold everything" is consistent; test it through the full enumeration
        return _enum(W, M, S, g, lam) == W
    hi = F(1)
    while not stays(hi):
        hi *= 2
    lo = F(0)
    if stays(lo):
        return 0.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if stays(mid):
            hi = mid
        else:
            lo = mid
    return float(hi)


def covers(test):
    if test["call"] == "no_trade_threshold":
        return len(test["args"][0]) <= 6
    return True


def check(ref):
    rng = random.Random(10)
    fails = []
    for trial in range(30):
        n = rng.randint(1, 8)
        A = [[rng.gauss(0, 0.2) for _ in range(n)] for _ in range(n + 2)]
        cov = [[sum(A[k][i] * A[k][j] for k in range(n + 2)) for j in range(n)] for i in range(n)]
        w0 = [rng.uniform(-0.5, 0.5) for _ in range(n)]
        mu = [rng.uniform(-0.05, 0.1) for _ in range(n)]
        g, lam = rng.uniform(0.5, 5), rng.uniform(0, 0.02)
        w = ref["rebalance_l1"](w0, mu, cov, g, lam)
        for i in range(n):
            r = mu[i] - g * sum(cov[i][j] * w[j] for j in range(n))
            d = w[i] - w0[i]
            bad = (abs(r) > lam + 1e-10) if abs(d) <= 1e-13 else abs(r - lam * (1 if d > 0 else -1)) > 1e-10
            if bad:
                fails.append(f"trial {trial}: subgradient condition fails at asset {i}")
                break
    return fails
