"""Independent oracle for Fama-MacBeth, in exact Fractions.

Each period's regression is solved by exact Gram-Schmidt on the design columns (1, x_1..x_K) and back-substitution
in the resulting triangular system (a QR-type solve, no normal equations); a column that becomes exactly zero means
a singular period, which is skipped. Means and sample variances are exact. The Newey-West variance is computed as a
quadratic form over all pairs of periods, Var = (1/T'^2) sum_s sum_t w(|s - t|) d_s d_t with Bartlett weights
w(l) = 1 - l/(L+1) for l <= L (and 0 beyond), instead of the reference's sum over lags. Only square roots are
decimals. check() tests on the reference that adding a constant to every return in a period moves only the
intercept, and that rescaling a characteristic rescales its slope but leaves its t-statistic unchanged.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction


def _F(x):
    return Fraction(repr(float(x)))


def _ols(X, y):
    """Coefficients of y on the columns X (lists), by Gram-Schmidt X = Q R with R unit upper triangular."""
    k = len(X)
    Q, R = [], [[Fraction(0)] * k for _ in range(k)]
    for j in range(k):
        v = list(X[j])
        for i, q in enumerate(Q):
            qq = sum(a * a for a in q)
            c = sum(a * b for a, b in zip(v, q)) / qq
            R[i][j] = c
            v = [a - c * b for a, b in zip(v, q)]
        if not any(v):
            return None
        R[j][j] = Fraction(1)
        Q.append(v)
    z = [sum(a * b for a, b in zip(y, q)) / sum(a * a for a in q) for q in Q]      # y = Q z + residual
    beta = [Fraction(0)] * k
    for i in range(k - 1, -1, -1):
        beta[i] = z[i] - sum(R[i][j] * beta[j] for j in range(i + 1, k))
    return beta


def _slopes(returns, exposures):
    out = []
    for r_t, x_t in zip(returns, exposures):
        rows = [(x, r) for r, x in zip(r_t, x_t) if r is not None and x is not None and all(v is not None for v in x)]
        if not rows:
            continue
        k = len(rows[0][0]) + 1
        if len(rows) < k + 1:
            continue
        cols = [[Fraction(1)] * len(rows)] + [[_F(x[j]) for x, _ in rows] for j in range(k - 1)]
        b = _ols(cols, [_F(r) for _, r in rows])
        if b is not None:
            out.append(b)
    return out


def _t(mean, var):
    if var <= 0:
        return None
    with localcontext() as c:
        c.prec = 50
        q = mean * mean / var
        r = (D(q.numerator) / D(q.denominator)).sqrt()
        return float(r if mean >= 0 else -r)


def fama_macbeth(returns, exposures):
    lam = _slopes(returns, exposures)
    T = len(lam)
    if T < 2:
        return None
    k = len(lam[0])
    means = [sum(l[j] for l in lam) / T for j in range(k)]
    ts = [_t(means[j], sum((l[j] - means[j]) ** 2 for l in lam) / (T - 1) / T) for j in range(k)]
    return [[float(m) for m in means], ts]


def fama_macbeth_nw(returns, exposures, lags):
    lam = _slopes(returns, exposures)
    T = len(lam)
    if T < 2:
        return None
    k = len(lam[0])
    w = lambda l: 1 - Fraction(l, lags + 1) if l <= lags else Fraction(0)
    out = []
    for j in range(k):
        m = sum(l[j] for l in lam) / T
        d = [l[j] - m for l in lam]
        v = sum(w(abs(s - t)) * d[s] * d[t] for s in range(T) for t in range(T)) / (T * T)
        out.append(_t(m, v))
    return out


def check(ref):
    import random
    rng = random.Random(23)
    fails = []
    for trial in range(10):
        T, N = rng.randint(5, 20), rng.randint(6, 25)
        X = [[[round(rng.gauss(0, 1), 3), round(rng.gauss(0, 1), 3)] for _ in range(N)] for _ in range(T)]
        R = [[round(rng.gauss(0, 0.02) + 0.003 * x[0], 5) for x in row] for row in X]
        base = ref["fama_macbeth"](R, X)
        R2 = [[r + 0.01 * (t + 1) for r in row] for t, row in enumerate(R)]
        sh = ref["fama_macbeth"](R2, X)
        if any(abs(a - b) > 1e-12 for a, b in zip(base[0][1:], sh[0][1:])):
            fails.append(f"shifting a period's returns moves the slopes (trial {trial})")
        X3 = [[[5 * x[0], x[1]] for x in row] for row in X]
        sc = ref["fama_macbeth"](R, X3)
        if abs(sc[0][1] * 5 - base[0][1]) > 1e-12 or abs(sc[1][1] - base[1][1]) > 1e-9 * abs(base[1][1]):
            fails.append(f"rescaling a characteristic does not just rescale its slope (trial {trial})")
    return fails
