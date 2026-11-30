"""Independent oracle for two-fund-theorem, in exact rational arithmetic (fractions.Fraction).

The reference uses the closed forms in a, b, c and a centred mean. The oracle uses none of them: for each target
mean it solves the bordered (Lagrange) system

    [ 2S  1  mu ] [ w  ]   [ 0 ]
    [ 1'  0  0  ] [ l1 ] = [ 1 ]
    [ mu' 0  0  ] [ l2 ]   [ m ]

exactly by Gauss-Jordan elimination. The line is g = w(0), h = w(1) - w(0); variances and covariances are the
exact quadratic forms w(m1)' S w(m2); the zero-beta mean is the root of the affine function
m2 -> w(m)' S w(m2), found from its values at m2 = 0 and m2 = 1. The constants are exact quadratic forms in
S^-1 1 and S^-1 mu. Positive definiteness is decided by exact leading principal minors.

check(ref) verifies the two-fund property on the reference: the portfolio g + h m has budget 1 and mean m, and
any affine combination of two frontier portfolios has exactly the frontier variance at its mean."""
import math
import random
from fractions import Fraction as F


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


def _setup(mu, cov, need_frontier=True):
    S = [[F(v) for v in row] for row in cov]
    if not _pd(S):
        return None
    m = [F(v) for v in mu]
    if need_frontier and max(mu) - min(mu) < 1e-12:
        return None
    return S, m


def _w(S, m, target):
    n = len(m)
    K = [[2 * S[i][j] for j in range(n)] + [F(1), m[i]] for i in range(n)]
    K.append([F(1)] * n + [F(0), F(0)])
    K.append(m[:] + [F(0), F(0)])
    return _solve(K, [F(0)] * n + [F(1), F(target)])[:n]


def _quad(S, u, v):
    n = len(u)
    return sum(u[i] * S[i][j] * v[j] for i in range(n) for j in range(n))


def frontier_constants(mu, cov):
    k = _setup(mu, cov, need_frontier=False)
    if k is None:
        return None
    S, m = k
    n = len(m)
    y, x = _solve(S, [F(1)] * n), _solve(S, m)
    a, b, c = _quad(S, y, y), _quad(S, y, x), _quad(S, x, x)       # 1'S^-1 1 = y'Sy, etc.
    return [float(a), float(b), float(c), float(a * c - b * b)]


def frontier_line(mu, cov):
    k = _setup(mu, cov)
    if k is None:
        return None
    S, m = k
    w0, w1 = _w(S, m, 0), _w(S, m, 1)
    return {"g": [float(v) for v in w0], "h": [float(p - q) for p, q in zip(w1, w0)]}


def frontier_variance(mu, cov, target):
    k = _setup(mu, cov)
    if k is None:
        return None
    S, m = k
    w = _w(S, m, target)
    return float(_quad(S, w, w))


def frontier_covariance(mu, cov, m1, m2):
    k = _setup(mu, cov)
    if k is None:
        return None
    S, m = k
    return float(_quad(S, _w(S, m, m1), _w(S, m, m2)))


def zero_beta_mean(mu, cov, mm):
    k = _setup(mu, cov)
    if k is None:
        return None
    S, m = k
    wm = _w(S, m, mm)
    f0, f1 = _quad(S, wm, _w(S, m, 0)), _quad(S, wm, _w(S, m, 1))
    slope = f1 - f0
    n = len(m)
    y, x = _solve(S, [F(1)] * n), _solve(S, m)
    m0 = sum(x) / sum(y)
    if abs(F(mm) - m0) <= F(1e-9) * (abs(F(mm)) + abs(m0)):
        return None
    return float(-f0 / slope)


def check(ref):
    rng = random.Random(4)
    fails = []
    for trial in range(30):
        n = rng.randint(2, 7)
        A = [[rng.gauss(0, 0.2) for _ in range(n)] for _ in range(n + 3)]
        cov = [[sum(A[k][i] * A[k][j] for k in range(n + 3)) for j in range(n)] for i in range(n)]
        mu = [rng.uniform(0.0, 0.15) for _ in range(n)]
        line = ref["frontier_line"](mu, cov)
        for m in (rng.uniform(-0.1, 0.3), rng.uniform(-0.1, 0.3)):
            w = [g + h * m for g, h in zip(line["g"], line["h"])]
            if not (math.isclose(sum(w), 1.0, rel_tol=1e-9) and math.isclose(sum(a * b for a, b in zip(w, mu)), m, rel_tol=1e-9, abs_tol=1e-12)):
                fails.append(f"trial {trial}: g + h m misses the budget or the mean")
        m1, m2, al = rng.uniform(0, 0.2), rng.uniform(0, 0.2), rng.uniform(-2, 3)
        w1 = [g + h * m1 for g, h in zip(line["g"], line["h"])]
        w2 = [g + h * m2 for g, h in zip(line["g"], line["h"])]
        w = [al * p + (1 - al) * q for p, q in zip(w1, w2)]
        mean = sum(a * b for a, b in zip(w, mu))
        var = sum(w[i] * cov[i][j] * w[j] for i in range(n) for j in range(n))
        if not math.isclose(var, ref["frontier_variance"](mu, cov, mean), rel_tol=1e-8):
            fails.append(f"trial {trial}: a combination of two frontier portfolios is off the frontier")
    return fails
