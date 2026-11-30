"""Independent oracle for EMA smoothing of an AR(1) signal: a state-space covariance computation, in exact Fractions.

The pair x_t = (s_t, e_t) is a VAR(1): x_t = A x_{t-1} + b eps_t with A = [[rho, 0], [(1 - lam) rho, lam]] and
b = (1, 1 - lam), Var(eps) = 1 - rho^2 (so Var(s) = 1). Its stationary covariance P solves the discrete Lyapunov
equation P = A P A' + b b' Var(eps): three linear equations in (P_ss, P_se, P_ee), solved by exact Gaussian
elimination. The lag-one covariance is A P. Everything requested is read off P and A P (only the final square root
is a 50-digit decimal), with no use of the series sums or closed forms. lambda_for_turnover inverts the oracle's own
turnover function by bisection (it decreases in lam). check() simulates the reference's model (seeded, 400,000
steps) and compares the sample IC retained, autocorrelation and turnover ratio with the reference to 1.5%.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction


def _F(x):
    return Fraction(repr(float(x)))


def _solve(M, v):
    n = len(M)
    a = [row[:] + [x] for row, x in zip(M, v)]
    for c in range(n):
        p = next(r for r in range(c, n) if a[r][c] != 0)
        a[c], a[p] = a[p], a[c]
        for r in range(n):
            if r != c and a[r][c] != 0:
                f = a[r][c] / a[c][c]
                a[r] = [x - f * y for x, y in zip(a[r], a[c])]
    return [a[i][n] / a[i][i] for i in range(n)]


def _moments(rho, lam):
    r, l = _F(rho), _F(lam)
    A = [[r, Fraction(0)], [(1 - l) * r, l]]
    b = [Fraction(1), 1 - l]
    q = 1 - r * r
    idx = [(0, 0), (0, 1), (1, 1)]
    # unknowns p00, p01, p11; equation for entry (i, j): P_ij - sum_kl A_ik A_jl P_kl = b_i b_j q
    rows, rhs = [], []
    for i, j in idx:
        coef = [Fraction(0)] * 3
        coef[idx.index((i, j))] += 1
        for k in range(2):
            for m in range(2):
                key = (min(k, m), max(k, m))
                coef[idx.index(key)] -= A[i][k] * A[j][m]
        rows.append(coef)
        rhs.append(b[i] * b[j] * q)
    p00, p01, p11 = _solve(rows, rhs)
    P = [[p00, p01], [p01, p11]]
    G = [[sum(A[i][k] * P[k][j] for k in range(2)) for j in range(2)] for i in range(2)]     # Cov(x_t, x_{t-1})
    return P, G


def _sqrt(q):
    with localcontext() as c:
        c.prec = 50
        return float((D(q.numerator) / D(q.denominator)).sqrt())


def ema_ic_retained(rho, lam):
    P, _ = _moments(rho, lam)
    return _sqrt(P[0][1] ** 2 / (P[0][0] * P[1][1]))


def ema_autocorr(rho, lam):
    P, G = _moments(rho, lam)
    return float(G[1][1] / P[1][1])


def _turnover(rho, lam):
    P, G = _moments(rho, lam)
    return (1 - G[1][1] / P[1][1]) / (1 - G[0][0] / P[0][0])


def ema_turnover_ratio(rho, lam):
    return _sqrt(_turnover(rho, lam))


def lambda_for_turnover(rho, ratio):
    q = _F(ratio) ** 2
    if not 0 < q <= 1:
        return None
    if q == 1:
        return 0.0
    lo, hi = Fraction(0), Fraction(1) - Fraction(1, 10 ** 30)
    for _ in range(110):
        mid = (lo + hi) / 2
        mid = Fraction(round(mid * 2 ** 120), 2 ** 120)
        if _turnover_exact(rho, mid) > q:
            lo = mid
        else:
            hi = mid
    return float((lo + hi) / 2)


def _turnover_exact(rho, lam):
    """_turnover with an exact Fraction lam (no float rounding of the bisection point)."""
    r = _F(rho)
    A = [[r, Fraction(0)], [(1 - lam) * r, lam]]
    b = [Fraction(1), 1 - lam]
    q = 1 - r * r
    idx = [(0, 0), (0, 1), (1, 1)]
    rows, rhs = [], []
    for i, j in idx:
        coef = [Fraction(0)] * 3
        coef[idx.index((i, j))] += 1
        for k in range(2):
            for m in range(2):
                coef[idx.index((min(k, m), max(k, m)))] -= A[i][k] * A[j][m]
        rows.append(coef)
        rhs.append(b[i] * b[j] * q)
    p00, p01, p11 = _solve(rows, rhs)
    g00 = r * p00
    g11 = A[1][0] * p01 + A[1][1] * p11
    return (1 - g11 / p11) / (1 - g00 / p00)


def check(ref):
    import math
    import random
    rng = random.Random(17)
    fails = []
    for rho, lam in ((0.5, 0.5), (0.9, 0.8), (0.0, 0.7), (-0.4, 0.3)):
        s = e = 0.0
        sd = math.sqrt(1 - rho * rho)
        xs, es = [], []
        for t in range(400000):
            s = rho * s + rng.gauss(0, sd)
            e = lam * e + (1 - lam) * s
            if t > 1000:
                xs.append(s)
                es.append(e)
        n = len(xs)
        mx, me = sum(xs) / n, sum(es) / n
        vx = sum((a - mx) ** 2 for a in xs) / n
        ve = sum((a - me) ** 2 for a in es) / n
        cxe = sum((a - mx) * (b - me) for a, b in zip(xs, es)) / n
        ae = sum((a - me) * (b - me) for a, b in zip(es[1:], es[:-1])) / (n - 1) / ve
        ax = sum((a - mx) * (b - mx) for a, b in zip(xs[1:], xs[:-1])) / (n - 1) / vx
        sim = {"ema_ic_retained": cxe / math.sqrt(vx * ve), "ema_autocorr": ae,
               "ema_turnover_ratio": math.sqrt((1 - ae) / (1 - ax))}
        for name, v in sim.items():
            if abs(ref[name](rho, lam) - v) > 0.015 * max(abs(v), 0.1):
                fails.append(f"{name}({rho}, {lam}) = {ref[name](rho, lam)}, simulation gives {v}")
    return fails
