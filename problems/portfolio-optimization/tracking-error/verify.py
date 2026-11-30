"""Independent oracle for tracking-error, in exact rational arithmetic (fractions.Fraction).

- Tracking error and information ratio: the active variance is evaluated exactly and square-rooted in 40-digit
  decimals; the "no risk" rule is applied to the exact variance.
- Best active bet: no centring of the means. The Lagrange system for "maximise mu'x subject to 1'x = 0 and
  x' S x fixed", [[S, 1], [1', 0]] [u; l] = [mu; 0], is solved exactly by Gauss-Jordan elimination (u is the
  optimal direction up to scale); then u is scaled to the target tracking error. Positive definiteness is decided
  by exact leading principal minors.
- Realised numbers: exact mean and sum of squared deviations of the active returns.

check(ref) tests optimality of the best bet directly: random zero-sum positions scaled to the same tracking
error never have a higher expected active return."""
import math
import random
from decimal import Decimal, getcontext
from fractions import Fraction as F

getcontext().prec = 40


def _sqrt(q):
    return float((Decimal(q.numerator) / Decimal(q.denominator)).sqrt()) if q > 0 else 0.0


def _quad(x, cov):
    n = len(x)
    return sum(x[i] * F(cov[i][j]) * x[j] for i in range(n) for j in range(n))


def tracking_error(weights, bench, cov):
    x = [F(w) - F(b) for w, b in zip(weights, bench)]
    return _sqrt(_quad(x, cov))


def information_ratio(weights, bench, mu, cov):
    x = [F(w) - F(b) for w, b in zip(weights, bench)]
    q = _quad(x, cov)
    bound = F(sum(abs(float(x[i])) * math.sqrt(cov[i][i]) for i in range(len(x)))) ** 2
    if q <= F(1e-14) * bound:
        return None
    return float(sum(F(m) * v for m, v in zip(mu, x))) / _sqrt(q)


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


def best_active(mu, cov, te_target):
    S = [[F(v) for v in row] for row in cov]
    if not _pd(S) or max(mu) - min(mu) < 1e-12:
        return None
    n = len(mu)
    K = [S[i][:] + [F(1)] for i in range(n)] + [[F(1)] * n + [F(0)]]
    u = _solve(K, [F(m) for m in mu] + [F(0)])[:n]
    q = sum(u[i] * S[i][j] * u[j] for i in range(n) for j in range(n))
    scale = te_target / _sqrt(q)
    return [float(v) * scale for v in u]


def realised_tracking(port_returns, bench_returns, periods_per_year):
    d = [F(p) - F(b) for p, b in zip(port_returns, bench_returns)]
    n = len(d)
    if n < 2 or len(set(d)) == 1:
        return None
    m = sum(d) / n
    var = sum((v - m) ** 2 for v in d) / (n - 1)
    sd = _sqrt(var)
    rp = math.sqrt(periods_per_year)
    return [sd * rp, float(m) / sd * rp]


def check(ref):
    rng = random.Random(8)
    fails = []
    for trial in range(30):
        n = rng.randint(2, 7)
        A = [[rng.gauss(0, 0.2) for _ in range(n)] for _ in range(n + 3)]
        cov = [[sum(A[k][i] * A[k][j] for k in range(n + 3)) for j in range(n)] for i in range(n)]
        mu = [rng.uniform(0.0, 0.15) for _ in range(n)]
        tau = rng.uniform(0.01, 0.1)
        x = ref["best_active"](mu, cov, tau)
        zero = [0.0] * n
        if not (math.isclose(sum(x), 0.0, abs_tol=1e-10) and math.isclose(ref["tracking_error"](x, zero, cov), tau, rel_tol=1e-9)):
            fails.append(f"trial {trial}: the best bet is not zero-sum with the target tracking error")
        best = sum(a * b for a, b in zip(mu, x))
        for _ in range(100):
            p = [rng.gauss(0, 1) for _ in range(n)]
            mp = sum(p) / n
            p = [v - mp for v in p]
            s = tau / ref["tracking_error"](p, zero, cov)
            if sum(a * b * s for a, b in zip(mu, p)) > best * (1 + 1e-12) + 1e-15:
                fails.append(f"trial {trial}: a random zero-sum bet beats the best bet")
                break
    return fails
