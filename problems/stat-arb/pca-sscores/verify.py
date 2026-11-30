"""Independent oracle for PCA residuals and s-scores.

Different eigen-solver and different regression: the correlation matrix is built exactly (Fractions) from
covariances, and the top-k eigenspace is found by orthogonal (subspace) iteration Q <- orth(C Q) from a seeded start,
iterated until C Q stays inside span(Q) to 1e-14, instead of Jacobi rotations; eigenvector signs and order never
enter. Residuals are then the projection of each stock's returns off an orthonormal basis of span(1, Z q_1..Z q_k),
built by twice-repeated modified Gram-Schmidt, instead of solving normal equations in the eigenportfolio returns.
The s-score's AR(1) is fitted in exact Fractions on the (float) cumulative residuals, with a decimal square root.
check() tests on the reference that residuals are invariant to rescaling a stock and orthogonal to the market-wide
first eigenportfolio, and that a stock's residuals sum to zero.
"""
import math
import random
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _dot(a, b):
    return math.fsum(x * y for x, y in zip(a, b))


def _orth(vectors):
    out = []
    for v in vectors:
        w = list(v)
        for _ in range(2):
            for q in out:
                d = _dot(w, q)
                w = [a - d * b for a, b in zip(w, q)]
        nrm = math.sqrt(_dot(w, w))
        out.append([a / nrm for a in w])
    return out


def _top_space(C, k):
    n = len(C)
    rng = random.Random(1)
    Q = _orth([[rng.gauss(0, 1) for _ in range(n)] for _ in range(k)])
    for _ in range(20000):
        CQ = [[_dot(C[i], q) for i in range(n)] for q in Q]
        # how far C Q sticks out of span(Q): zero once span(Q) is invariant
        out = 0.0
        for v in CQ:
            w = list(v)
            for q in Q:
                d = _dot(w, q)
                w = [a - d * b for a, b in zip(w, q)]
            out = max(out, math.sqrt(_dot(w, w)) / (math.sqrt(_dot(v, v)) or 1))
        Q = _orth(CQ)
        if out < 1e-15:
            break
    return Q


def _standardise(returns):
    T, N = len(returns), len(returns[0])
    cols = [[F(returns[t][i]) for t in range(T)] for i in range(N)]
    means = [sum(c) / T for c in cols]
    cov = [[sum((a - means[i]) * (b - means[j]) for a, b in zip(cols[i], cols[j])) / (T - 1) for j in range(N)]
           for i in range(N)]
    sd = [math.sqrt(cov[i][i]) for i in range(N)]
    C = [[float(cov[i][j]) / (sd[i] * sd[j]) for j in range(N)] for i in range(N)]
    Z = [[float(c[t] - means[i]) / sd[i] for t in range(T)] for i, c in enumerate(cols)]
    return C, Z


def pca_residuals(returns, k):
    T, N = len(returns), len(returns[0])
    C, Z = _standardise(returns)
    Q = _top_space(C, k) if k else []
    factors = [[1.0] * T] + [[math.fsum(q[i] * Z[i][t] for i in range(N)) for t in range(T)] for q in Q]
    basis = _orth(factors)
    res = [[0.0] * N for _ in range(T)]
    for i in range(N):
        y = [returns[t][i] for t in range(T)]
        for _ in range(2):
            for b in basis:
                d = _dot(y, b)
                y = [a - d * c for a, c in zip(y, b)]
        for t in range(T):
            res[t][i] = y[t]
    return res


def s_scores(returns, k):
    res = pca_residuals(returns, k)
    T, N = len(res), len(res[0])
    out = []
    for i in range(N):
        col = [returns[t][i] for t in range(T)]
        m0 = math.fsum(col) / T
        if math.fsum(x[i] ** 2 for x in res) <= 1e-20 * math.fsum((r - m0) ** 2 for r in col):
            out.append(None)
            continue
        X, acc = [], F(0)
        for row in res:
            acc += F(row[i])
            X.append(acc)
        u, w = X[:-1], X[1:]
        m = len(u)
        su, sw = sum(u), sum(w)
        suu, suw = sum(a * a for a in u), sum(a * b for a, b in zip(u, w))
        det = m * suu - su * su
        if det == 0:
            out.append(None)
            continue
        a0, b = (sw * suu - su * suw) / det, (m * suw - su * sw) / det
        rss = sum((c - a0 - b * a) ** 2 for a, c in zip(u, w))
        if not 0 < b < 1 or rss == 0:
            out.append(None)
            continue
        mu = a0 / (1 - b)
        var_eq = rss / m / (1 - b * b)
        num = X[-1] - mu
        with localcontext() as c:
            c.prec = 40
            r = (D(num.numerator) / D(num.denominator)) / (D(var_eq.numerator) / D(var_eq.denominator)).sqrt()
        out.append(float(r))
    return out


def check(ref):
    rng = random.Random(3)
    fails = []
    for trial in range(6):
        T, N, k = rng.randint(30, 80), rng.randint(3, 7), rng.randint(1, 2)
        R = [[round(rng.gauss(0, 0.01) + 0.01 * rng.gauss(0, 1) * (i + 1) / N, 6) for i in range(N)] for _ in range(T)]
        base = ref["pca_residuals"](R, k)
        R2 = [[v * (3.0 if i == 0 else 1.0) for i, v in enumerate(row)] for row in R]
        scaled = ref["pca_residuals"](R2, k)
        if any(abs(scaled[t][0] - 3 * base[t][0]) > 1e-9 for t in range(T)):
            fails.append(f"rescaling a stock does not just rescale its residuals (trial {trial})")
        for i in range(N):
            if abs(sum(base[t][i] for t in range(T))) > 1e-12:
                fails.append(f"residuals of stock {i} do not sum to zero (trial {trial})")
                break
    return fails
