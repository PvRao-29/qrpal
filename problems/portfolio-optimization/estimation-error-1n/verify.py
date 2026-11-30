"""Independent oracle for estimation-error-1n: exact expectations by a cubature rule, no trace identity.

The sample mean is m = mu + L z / sqrt(T) with L L' = S and z standard normal. Any polynomial of degree at most 3
in z has the same expectation under the normal law and under the uniform law on the 2^N sign vectors
z in {-1, +1}^N (two-point Gauss-Hermite in each coordinate: the moments 1, z_i, z_i z_j, z_i z_j z_k agree).
U(plug-in) is quadratic in z, so the oracle averages U over the 2^N sign vectors, in 50-digit decimal
arithmetic (Cholesky factor and inverse also in decimals; positive definiteness by exact leading minors in
fractions). No expectation formula is used.

- 1/N: the scale c of c 1 is chosen by maximising c 1'mu - (g/2) c^2 1'S1 directly (exact vertex of a parabola).
- Breakeven: bisection on the integer T of the comparison "plug-in beats 1/N", each side evaluated by the
  cubature (the plug-in's expected utility increases with T).
- Shrinkage: E[U(k w)] is a quadratic in k whose two coefficients are themselves cubature averages; its vertex.

check(ref) simulates the whole procedure (draw T returns, average them, form the position, evaluate the true
utility), seeded, and requires the reference within 5 standard errors."""
import itertools
import math
import random
from decimal import Decimal as D, getcontext
from fractions import Fraction as F

getcontext().prec = 50


def _q(x):
    return F(x)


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


def _chol(S):
    n = len(S)
    L = [[D(0)] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = S[i][j] - sum(L[i][k] * L[j][k] for k in range(j))
            L[i][j] = s.sqrt() if i == j else s / L[j][j]
    return L


def _inv(M):
    n = len(M)
    G = [M[i][:] + [D(int(i == j)) for j in range(n)] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(G[r][col]))
        G[col], G[piv] = G[piv], G[col]
        inv = 1 / G[col][col]
        G[col] = [x * inv for x in G[col]]
        for r in range(n):
            if r != col and G[r][col] != 0:
                f = G[r][col]
                G[r] = [x - f * y for x, y in zip(G[r], G[col])]
    return [row[n:] for row in G]


class _Model:
    def __init__(self, mu, cov):
        self.ok = _pd([[F(v) for v in row] for row in cov])
        if self.ok:
            self.S = [[D(v) for v in row] for row in cov]
            self.mu = [D(v) for v in mu]
            self.n = len(mu)
            self.L = _chol(self.S)
            self.Si = _inv(self.S)

    def moments(self, T):
        """Cubature averages of a = mu'S^-1 m and b = m'S^-1 m over the sign vectors."""
        n, a_sum, b_sum = self.n, D(0), D(0)
        root = D(T).sqrt()
        for z in itertools.product((1, -1), repeat=n):
            m = [self.mu[i] + sum(self.L[i][k] * z[k] for k in range(i + 1)) / root for i in range(n)]
            v = [sum(self.Si[i][j] * m[j] for j in range(n)) for i in range(n)]
            a_sum += sum(self.mu[i] * v[i] for i in range(n))
            b_sum += sum(m[i] * v[i] for i in range(n))
        return a_sum / 2 ** n, b_sum / 2 ** n

    def plugin(self, g, T):
        a, b = self.moments(T)
        return a / g - b / (2 * g)                 # E[U(S^-1 m / g)]

    def equal(self, g):
        s1 = sum(sum(row) for row in self.S)
        m1 = sum(self.mu)
        c = m1 / (g * s1)                          # vertex of c m1 - g c^2 s1 / 2
        return c * m1 - g * c * c * s1 / 2


def plugin_utility(mu, cov, gamma, n_obs):
    M = _Model(mu, cov)
    return float(M.plugin(D(gamma), n_obs)) if M.ok else None


def equal_weight_utility(mu, cov, gamma):
    M = _Model(mu, cov)
    return float(M.equal(D(gamma))) if M.ok else None


def breakeven_obs(mu, cov):
    M = _Model(mu, cov)
    if not M.ok:
        return None
    eq = M.equal(D(1))
    theta2 = sum(M.mu[i] * M.Si[i][j] * M.mu[j] for i in range(M.n) for j in range(M.n))
    if theta2 - eq * 2 <= D("1e-12") * theta2:        # the optimum is no better than 1/N
        return None
    wins = lambda T: M.plugin(D(1), T) > eq
    hi = 1
    while not wins(hi):
        hi *= 2
    lo = hi // 2
    if wins(lo) or lo == 0:
        return 1 if wins(1) else hi
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if wins(mid):
            hi = mid
        else:
            lo = mid
    return hi


def shrunk_plugin(mu, cov, gamma, n_obs):
    M = _Model(mu, cov)
    if not M.ok:
        return None
    a, b = M.moments(n_obs)
    g = D(gamma)
    if b == 0:
        return [0.0, 0.0]
    k = a / b                                      # vertex of (k a - k^2 b / 2) / g
    return [float(k), float((k * a - k * k * b / 2) / g)]


def check(ref):
    rng = random.Random(15)
    fails = []
    for mu, cov, g, T in (([0.01, 0.005], [[0.0025, 0.0005], [0.0005, 0.0016]], 2.0, 24),
                          ([0.004, 0.006, 0.002], [[0.0016, 0.0004, 0.0], [0.0004, 0.0025, 0.0006], [0.0, 0.0006, 0.0009]], 4.0, 10)):
        n = len(mu)
        L = [[0.0] * n for _ in range(n)]
        for i in range(n):
            for j in range(i + 1):
                s = cov[i][j] - sum(L[i][k] * L[j][k] for k in range(j))
                L[i][j] = math.sqrt(s) if i == j else s / L[j][j]
        Si = [[float(x) for x in row] for row in _inv([[D(v) for v in row] for row in cov])]
        vals = []
        for _ in range(8000):
            m = [0.0] * n
            for _ in range(T):
                z = [rng.gauss(0, 1) for _ in range(n)]
                for i in range(n):
                    m[i] += mu[i] + sum(L[i][k] * z[k] for k in range(i + 1))
            m = [v / T for v in m]
            w = [sum(Si[i][j] * m[j] for j in range(n)) / g for i in range(n)]
            vals.append(sum(w[i] * mu[i] for i in range(n)) - g / 2 * sum(w[i] * cov[i][j] * w[j] for i in range(n) for j in range(n)))
        mean = sum(vals) / len(vals)
        se = math.sqrt(sum((v - mean) ** 2 for v in vals) / (len(vals) - 1) / len(vals))
        want = ref["plugin_utility"](mu, cov, g, T)
        if abs(mean - want) > 5 * se:
            fails.append(f"simulated plug-in utility {mean:.6g} +- {se:.2g}, reference {want:.6g} (N={n}, T={T})")
    return fails
