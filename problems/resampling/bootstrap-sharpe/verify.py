"""Independent oracle for the Sharpe ratio standard errors.

Delta method: no influence function and no skewness/kurtosis formula. The oracle forms the exact plug-in
covariance matrix (fractions.Fraction) of the raw moment vector (r, r^2) (or (r1, r2, r1^2, r2^2) for two series),
takes the gradient of f(a, b) = a / sqrt(b - a^2) (or the difference of two such) by central finite differences in
60-digit decimal arithmetic, and returns sqrt(grad' Psi grad / n), the Ledoit-Wolf form of the delta method.

Bootstrap: each resample is turned into multiplicities of the original observations (counts), and its Sharpe
ratio is computed from count-weighted raw power sums in exact rational arithmetic, square-rooted in 50-digit
decimal; the mean and the B - 1 sample standard deviation of the B values are formed in decimal as well.

check() compares the reference's bootstrap and delta-method standard errors on large simulated samples (they
estimate the same quantity), and checks that a strategy compared with itself has zero difference and zero
standard errors."""
import math
from decimal import Decimal, localcontext, Context
from fractions import Fraction

C = Context(prec=60)


def _dec(q):
    return Decimal(q.numerator) / Decimal(q.denominator)


def _sr_counts(r, counts):
    n = sum(counts)
    s1 = sum(c * x for c, x in zip(counts, r))
    s2 = sum(c * x * x for c, x in zip(counts, r))
    var = s2 / n - (s1 / n) ** 2
    return _dec(s1 / n) / _dec(var).sqrt()


def _counts(idx, n):
    c = [0] * n
    for i in idx:
        c[i] += 1
    return c


def _sample_sd(vals):
    m = sum(vals) / len(vals)
    return (sum((v - m) ** 2 for v in vals) / (len(vals) - 1)).sqrt(), m


def bootstrap_sharpe_se(returns, resamples):
    with localcontext(C):
        R = [Fraction(x) for x in returns]
        n = len(R)
        m = sum(R) / n
        if n < 2 or sum((x - m) ** 2 for x in R) == 0:
            return None
        sr = _sr_counts(R, [1] * n)
        boot = [_sr_counts(R, _counts(idx, n)) for idx in resamples]
        se, mb = _sample_sd(boot)
        return [float(sr), float(mb - sr), float(se)]


def _grad(f, point):
    h = Decimal(10) ** -25
    out = []
    for k in range(len(point)):
        up = list(point)
        dn = list(point)
        up[k] += h
        dn[k] -= h
        out.append((f(up) - f(dn)) / (2 * h))
    return out


def _delta(series):
    """series: list of exact return lists on the same dates. Moment vector (r_1..r_k, r_1^2..r_k^2)."""
    n = len(series[0])
    k = len(series)
    rows = [[s[i] for s in series] + [s[i] * s[i] for s in series] for i in range(n)]
    means = [sum(row[j] for row in rows) / n for j in range(2 * k)]
    psi = [[sum((row[a] - means[a]) * (row[b] - means[b]) for row in rows) / n for b in range(2 * k)]
           for a in range(2 * k)]

    def f(p):
        sign = [1, -1]
        return sum(sign[j] * p[j] / (p[k + j] - p[j] * p[j]).sqrt() for j in range(k))

    g = _grad(f, [_dec(m) for m in means])
    q = sum(g[a] * _dec(psi[a][b]) * g[b] for a in range(2 * k) for b in range(2 * k))
    return float((max(q, Decimal(0)) / n).sqrt())


def delta_sharpe_se(returns):
    with localcontext(C):
        R = [Fraction(x) for x in returns]
        n = len(R)
        m = sum(R) / n
        if n < 2 or sum((x - m) ** 2 for x in R) == 0:
            return None
        return _delta([R])


def sharpe_difference(r1, r2, resamples):
    with localcontext(C):
        A, B = [Fraction(x) for x in r1], [Fraction(x) for x in r2]
        n = len(A)
        if n < 2 or len(set(A)) == 1 or len(set(B)) == 1:
            return None
        diff = _sr_counts(A, [1] * n) - _sr_counts(B, [1] * n)
        boot = []
        for idx in resamples:
            c = _counts(idx, n)
            boot.append(_sr_counts(A, c) - _sr_counts(B, c))
        se, _ = _sample_sd(boot)
        return [float(diff), _delta([A, B]), float(se)]


def check(ref):
    import random
    rng = random.Random(17)
    fails = []
    for kind in ("normal", "skewed"):
        n, B = 3000, 400
        if kind == "normal":
            r = [rng.gauss(0.1, 1.0) for _ in range(n)]
        else:
            r = [rng.expovariate(1.0) - 0.9 for _ in range(n)]
        R = [[rng.randrange(n) for _ in range(n)] for _ in range(B)]
        boot = ref["bootstrap_sharpe_se"](r, R)[2]
        delta = ref["delta_sharpe_se"](r)
        if not 0.85 < boot / delta < 1.15:
            fails.append(f"{kind} returns: bootstrap se {boot} and delta-method se {delta} disagree by more than 15%")
    r = [rng.gauss(0.05, 1.0) for _ in range(50)]
    R = [[rng.randrange(50) for _ in range(50)] for _ in range(30)]
    d = ref["sharpe_difference"](r, r, R)
    if any(abs(x) > 1e-12 for x in d):
        fails.append(f"a strategy against itself should give [0, 0, 0], got {d}")
    return fails
