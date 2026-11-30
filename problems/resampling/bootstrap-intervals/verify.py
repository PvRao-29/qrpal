"""Independent oracle for the three bootstrap intervals.

Every statistic is computed exactly: the mean as a Fraction, the sd as the 50-digit decimal square root of the
exact rational variance, so the ordering of the B bootstrap values and the comparison with theta_hat are exact.
Quantiles are interpolated in exact arithmetic. The normal distribution function is the 50-digit decimal Taylor
series of erf (no math.erf), and its inverse is found by bisection on that series to 1e-30. The jackknife values
come from literal leave-one-out recomputation in exact arithmetic. Only the final endpoints are rounded to floats.

check() tests properties of the reference: the basic interval is the percentile interval reflected about
theta_hat; with mirrored resamples of a symmetric sample (z0 = 0 and a = 0) the BCa interval equals the
percentile interval; shifting the data shifts every interval for the mean; scaling scales them for the sd."""
import math
from decimal import Decimal, localcontext, Context
from fractions import Fraction

CTX = Context(prec=50)


def _dec(q):
    return Decimal(q.numerator) / Decimal(q.denominator)


def _stat(v, stat):
    """Exact value: a Fraction for the mean, a 50-digit Decimal for the sd."""
    n = len(v)
    m = sum(v) / n
    if stat == "mean":
        return _dec(m)
    var = sum((x - m) ** 2 for x in v) / (n - 1)
    return _dec(var).sqrt()


def _quantile(vals, q):
    """vals sorted Decimals, q a Decimal in [0, 1]."""
    h = (len(vals) - 1) * q
    lo = int(h)                       # h >= 0
    if lo >= len(vals) - 1:
        return vals[-1]
    return vals[lo] + (h - lo) * (vals[lo + 1] - vals[lo])


def _erf(x):
    """erf by its Taylor series, 2/sqrt(pi) sum (-1)^k x^(2k+1) / (k! (2k+1)), summed until terms are negligible.
    For |x| > 6 erf is 1 to far beyond double precision."""
    if abs(x) > 6:
        return Decimal(1) if x > 0 else Decimal(-1)
    pi = Decimal("3.14159265358979323846264338327950288419716939937510582097494459")
    term, k, tot = x, 0, x
    with localcontext(Context(prec=80)):
        while True:
            k += 1
            term = -term * x * x / k
            add = term / (2 * k + 1)
            tot += add
            if abs(add) < Decimal(10) ** -70:
                break
        return 2 / pi.sqrt() * tot


def _Phi(z):
    return (1 + _erf(z / Decimal(2).sqrt())) / 2


def _Phi_inv(p):
    lo, hi = Decimal(-12), Decimal(12)
    while hi - lo > Decimal(10) ** -30:
        mid = (lo + hi) / 2
        if _Phi(mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def _setup(xs, resamples, stat):
    X = [Fraction(x) for x in xs]
    boot = sorted(_stat([X[i] for i in r], stat) for r in resamples)
    return X, boot, _stat(X, stat)


def percentile_interval(xs, resamples, stat, level):
    with localcontext(CTX):
        _, boot, _ = _setup(xs, resamples, stat)
        a = 1 - _dec(Fraction(level))
        return [float(_quantile(boot, a / 2)), float(_quantile(boot, 1 - a / 2))]


def basic_interval(xs, resamples, stat, level):
    with localcontext(CTX):
        _, boot, t = _setup(xs, resamples, stat)
        a = 1 - _dec(Fraction(level))
        return [float(2 * t - _quantile(boot, 1 - a / 2)), float(2 * t - _quantile(boot, a / 2))]


def bca_interval(xs, resamples, stat, level):
    with localcontext(CTX):
        X, boot, t = _setup(xs, resamples, stat)
        below = sum(1 for v in boot if v < t)
        if below in (0, len(boot)):
            return None
        z0 = _Phi_inv(Decimal(below) / len(boot))
        n = len(X)
        jack = [_stat(X[:i] + X[i + 1:], stat) for i in range(n)]
        jbar = sum(jack) / n
        d = [jbar - j for j in jack]
        s2 = sum(x * x for x in d)
        acc = sum(x ** 3 for x in d) / (6 * s2 * s2.sqrt()) if s2 > 0 else Decimal(0)
        L = _dec(Fraction(level))
        out = []
        for q in ((1 - L) / 2, (1 + L) / 2):
            z = _Phi_inv(q)
            w = 1 - acc * (z0 + z)
            if w <= 0:
                return None
            out.append(float(_quantile(boot, _Phi(z0 + (z0 + z) / w))))
        return out


def check(ref):
    import random
    rng = random.Random(21)
    fails = []
    close = lambda u, v: all(math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12) for a, b in zip(u, v))
    for trial in range(10):
        n = rng.randint(5, 25)
        xs = [round(rng.expovariate(1.0), 3) for _ in range(n)]
        R = [[rng.randrange(n) for _ in range(n)] for _ in range(rng.choice([99, 200, 500]))]
        stat, level = rng.choice(["mean", "sd"]), rng.choice([0.8, 0.9, 0.95])
        p = ref["percentile_interval"](xs, R, stat, level)
        b = ref["basic_interval"](xs, R, stat, level)
        t = sum(xs) / n if stat == "mean" else None
        if stat == "mean" and not close(b, [2 * t - p[1], 2 * t - p[0]]):
            fails.append(f"basic {b} is not percentile {p} reflected about {t}")
        if stat == "mean":
            shifted = [x + 100 for x in xs]
            for name in ("percentile_interval", "basic_interval", "bca_interval"):
                u, v = ref[name](xs, R, stat, level), ref[name](shifted, R, stat, level)
                if (u is None) != (v is None) or (u and not all(math.isclose(a + 100, c, rel_tol=1e-9) for a, c in zip(u, v))):
                    fails.append(f"{name} does not shift with the data: {u} -> {v}")
        else:
            scaled = [2 * x for x in xs]
            for name in ("percentile_interval", "basic_interval", "bca_interval"):
                u, v = ref[name](xs, R, stat, level), ref[name](scaled, R, stat, level)
                if (u is None) != (v is None) or (u and not close([2 * a for a in u], v)):
                    fails.append(f"{name} does not scale with the data: {u} -> {v}")
    # symmetric sample, resamples in mirrored pairs: half the bootstrap means fall below theta_hat, a = 0
    half = sorted(round(rng.uniform(0.1, 3), 3) for _ in range(6))
    xs = [-v for v in reversed(half)] + half
    n = len(xs)
    R = []
    while len(R) < 400:
        r = [rng.randrange(n) for _ in range(n)]
        if abs(sum(xs[i] for i in r)) > 1e-6:
            R += [r, [n - 1 - i for i in r]]
    for level in (0.8, 0.95):
        p, c = ref["percentile_interval"](xs, R, "mean", level), ref["bca_interval"](xs, R, "mean", level)
        if c is None or not all(math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12) for a, b in zip(p, c)):
            fails.append(f"z0 = a = 0 but BCa {c} differs from percentile {p}")
    return fails
