"""Independent oracle for the hedge-ratio problem.

The centred sums are exact Fractions. OLS slopes are ratios of them. Total least squares is found as an
eigenproblem instead of from the quadratic in b: the largest eigenvalue lam of [[Sxx, Sxy], [Sxy, Syy]] is located
by bisection on the characteristic polynomial (Sxx - lam)(Syy - lam) - Sxy^2 in 60-digit decimal arithmetic, and the
slope is read off its eigenvector, (lam - Sxx) / Sxy or Sxy / (lam - Syy), whichever has the larger denominator.
The reduced major axis is computed as the geometric mean of the two OLS slopes, with a decimal square root.
check() tests that TLS is symmetric (the slope of x on y is the reciprocal), that it lies between the two OLS slopes,
and that it is invariant to shifting either series.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _m(y, x):
    n = len(x)
    if n < 2:
        return None
    X, Y = [F(v) for v in x], [F(v) for v in y]
    xb, yb = sum(X) / n, sum(Y) / n
    return (sum((u - xb) ** 2 for u in X), sum((v - yb) ** 2 for v in Y),
            sum((u - xb) * (v - yb) for u, v in zip(X, Y)))


def _d(q):
    return D(q.numerator) / D(q.denominator)


def ols_hedge(y, x):
    m = _m(y, x)
    return None if m is None or m[0] == 0 else float(m[2] / m[0])


def reverse_hedge(y, x):
    m = _m(y, x)
    return None if m is None or m[2] == 0 else float(m[1] / m[2])


def tls_hedge(y, x):
    m = _m(y, x)
    if m is None:
        return None
    sxx, syy, sxy = m
    if sxy == 0:
        return 0.0 if sxx > syy else None
    with localcontext() as c:
        c.prec = 60
        a, b, s = _d(sxx), _d(syy), _d(sxy)
        p = lambda lam: (a - lam) * (b - lam) - s * s      # negative between the roots, positive above the largest
        lo, hi = max(a, b), a + b + abs(s)
        for _ in range(400):
            mid = (lo + hi) / 2
            if p(mid) < 0:
                lo = mid
            else:
                hi = mid
        lam = (lo + hi) / 2
        return float((lam - a) / s if lam - a >= lam - b else s / (lam - b))


def rma_hedge(y, x):
    m = _m(y, x)
    if m is None or m[2] == 0 or m[0] == 0:
        return None
    with localcontext() as c:
        c.prec = 50
        g = (_d(m[2] / m[0]) * _d(m[1] / m[2])).sqrt()
        return float(g if m[2] > 0 else -g)


def check(ref):
    import random
    rng = random.Random(11)
    fails = []
    for trial in range(40):
        n = rng.randint(3, 60)
        x = [round(rng.gauss(0, rng.choice([0.1, 1, 10])), 3) for _ in range(n)]
        b = rng.uniform(-3, 3)
        y = [round(b * u + rng.gauss(0, rng.choice([0.1, 1, 5])), 3) for u in x]
        t, t2 = ref["tls_hedge"](y, x), ref["tls_hedge"](x, y)
        o, r = ref["ols_hedge"](y, x), ref["reverse_hedge"](y, x)
        if None in (t, t2, o, r) or t == 0:
            continue
        if abs(t * t2 - 1) > 1e-9:
            fails.append(f"tls(y, x) * tls(x, y) = {t * t2}, not 1 (trial {trial})")
        if not min(abs(o), abs(r)) * (1 - 1e-12) <= abs(t) <= max(abs(o), abs(r)) * (1 + 1e-12):
            fails.append(f"TLS slope {t} is not between the OLS slopes {o} and {r} (trial {trial})")
        t3 = ref["tls_hedge"]([v + 1000 for v in y], [u - 77 for u in x])
        if abs(t3 - t) > 1e-7 * abs(t):
            fails.append(f"shifting the series changes the TLS slope (trial {trial})")
    return fails
