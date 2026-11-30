"""Independent oracle for max-diversification: enumeration of supports, comparing ratios directly.

No change of variables and no KKT test. On a support F, the ratio sigma'w / sqrt(w'Sw) has, up to scale, the
unique stationary direction w_F = S_FF^-1 sigma_F (Cauchy-Schwarz in the S_FF inner product). If that direction
is strictly positive it is a feasible long-only portfolio after normalising. The optimum is one of these
candidates (its own support's stationary point), so the oracle evaluates the squared ratio
(sigma'w)^2 / (w'Sw) of every candidate exactly and keeps the largest. Arithmetic is exact (fractions.Fraction)
except that each sigma_i = sqrt(S_ii) is a 40-digit decimal.

The follow-up functions are computed in the same exact arithmetic.

check(ref) tests invariance: scaling an asset's volatility rescales its weight, and the output never changes
when the covariance is multiplied by a constant."""
import itertools
import math
import random
from decimal import Decimal, getcontext
from fractions import Fraction as F

getcontext().prec = 40


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _sqrt(q):
    return F((Decimal(q.numerator) / Decimal(q.denominator)).sqrt())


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


def max_diversification(cov):
    n = len(cov)
    S = [[_q(v) for v in row] for row in cov]
    s = [_sqrt(S[i][i]) for i in range(n)]
    best, best_w = None, None
    for k in range(1, n + 1):
        for Fs in itertools.combinations(range(n), k):
            u = _solve([[S[i][j] for j in Fs] for i in Fs], [s[i] for i in Fs])
            if any(v <= 0 for v in u):
                continue
            w = [F(0)] * n
            for idx, i in enumerate(Fs):
                w[i] = u[idx]
            num = sum(s[i] * w[i] for i in range(n)) ** 2
            den = sum(w[i] * S[i][j] * w[j] for i in range(n) for j in range(n))
            r = num / den
            if best is None or r > best:
                best, best_w = r, w
    tot = sum(best_w)
    return [float(v / tot) for v in best_w]


def _parts(weights, cov):
    n = len(weights)
    w = [_q(v) for v in weights]
    S = [[_q(v) for v in row] for row in cov]
    s = [_sqrt(S[i][i]) for i in range(n)]
    u = [sum(S[i][j] * w[j] for j in range(n)) for i in range(n)]
    var = sum(w[i] * u[i] for i in range(n))
    bound = sum(abs(w[i]) * s[i] for i in range(n)) ** 2
    return w, s, u, var, var <= F(1e-14) * bound


def diversification_ratio(weights, cov):
    w, s, u, var, zero = _parts(weights, cov)
    if zero:
        return None
    return float(sum(a * b for a, b in zip(w, s)) / _sqrt(var))


def portfolio_correlations(weights, cov):
    w, s, u, var, zero = _parts(weights, cov)
    if zero:
        return None
    sv = _sqrt(var)
    return [float(u[i] / (s[i] * sv)) for i in range(len(w))]


def check(ref):
    rng = random.Random(12)
    fails = []
    for trial in range(25):
        n = rng.randint(2, 6)
        A = [[rng.gauss(0, 0.3) for _ in range(n)] for _ in range(n + 2)]
        cov = [[sum(A[k][i] * A[k][j] for k in range(n + 2)) for j in range(n)] for i in range(n)]
        w = ref["max_diversification"](cov)
        c = rng.uniform(0.2, 5)
        w2 = ref["max_diversification"]([[c * v for v in row] for row in cov])
        if not all(math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-11) for a, b in zip(w, w2)):
            fails.append(f"trial {trial}: scaling the covariance changes the weights")
        k = rng.randrange(n)
        f = rng.uniform(0.3, 3)
        cov3 = [[cov[i][j] * (f if i == k else 1) * (f if j == k else 1) for j in range(n)] for i in range(n)]
        w3 = ref["max_diversification"](cov3)
        expect = [w[i] / (f if i == k else 1) for i in range(n)]
        expect = [v / sum(expect) for v in expect]
        if not all(math.isclose(a, b, rel_tol=1e-8, abs_tol=1e-11) for a, b in zip(w3, expect)):
            fails.append(f"trial {trial}: scaling asset {k}'s volatility does not just rescale its weight")
    return fails
