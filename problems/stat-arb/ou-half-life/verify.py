"""Independent oracle for the OU half-life problem.

The AR(1) is fitted in exact Fractions by Cramer's rule on the raw normal equations of x_t on (1, x_{t-1}); the
shortcut regression is fitted separately, as its own regression of x_t - x_{t-1} on (1, x_{t-1}), rather than by
using lambda = phi - 1. Logarithms are 50-digit decimals, and the half-life is found by bisection on
mu + (x - mu) phi^(h/dt) reaching half the gap, i.e. phi^(h/dt) = 1/2, instead of from the closed form.
check() tests properties of the reference: kappa scales as 1/dt, shifting the series shifts mu and leaves kappa
alone, and the shortcut half-life is never below the exact one.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _reg(u, v):
    """OLS of v on (1, u) by Cramer's rule; None if u is constant."""
    n = len(u)
    su, sv = sum(u), sum(v)
    suu, suv = sum(a * a for a in u), sum(a * b for a, b in zip(u, v))
    det = n * suu - su * su
    if det == 0:
        return None
    return (sv * suu - su * suv) / det, (n * suv - su * sv) / det


def _d(q):
    return D(q.numerator) / D(q.denominator)


def ou_from_ar1(xs, dt):
    if len(xs) < 3:
        return None
    X = [F(v) for v in xs]
    f = _reg(X[:-1], X[1:])
    if f is None or not 0 < f[1] < 1:
        return None
    c, phi = f
    with localcontext() as ctx:
        ctx.prec = 50
        p, step = _d(phi), D(repr(float(dt)))
        kappa = -p.ln() / step
        lo, hi = D(0), step
        while (hi / step * p.ln()).exp() > D("0.5"):
            hi *= 2
        for _ in range(250):
            mid = (lo + hi) / 2
            if (mid / step * p.ln()).exp() > D("0.5"):
                lo = mid
            else:
                hi = mid
        return [float(kappa), float(c / (1 - phi)), float((lo + hi) / 2)]


def approx_half_life(xs, dt):
    if len(xs) < 3:
        return None
    X = [F(v) for v in xs]
    f = _reg(X[:-1], [b - a for a, b in zip(X[:-1], X[1:])])
    if f is None or f[1] >= 0:
        return None
    with localcontext() as ctx:
        ctx.prec = 50
        return float(-D(repr(float(dt))) * D(2).ln() / _d(f[1]))


def check(ref):
    import math
    import random
    rng = random.Random(8)
    fails = []
    for trial in range(30):
        phi, mu = rng.uniform(0.3, 0.99), rng.uniform(-5, 5)
        x, xs = mu, []
        for _ in range(rng.randint(20, 300)):
            xs.append(round(x, 4))
            x = mu + phi * (x - mu) + rng.gauss(0, 1)
        a = ref["ou_from_ar1"](xs, 1.0)
        if a is None:
            continue
        b = ref["ou_from_ar1"](xs, 0.25)
        if not math.isclose(b[0], 4 * a[0], rel_tol=1e-9):
            fails.append(f"kappa does not scale as 1/dt (trial {trial})")
        s = ref["ou_from_ar1"]([v + 7.5 for v in xs], 1.0)
        if not (math.isclose(s[0], a[0], rel_tol=1e-7) and math.isclose(s[1], a[1] + 7.5, rel_tol=1e-7, abs_tol=1e-7)):
            fails.append(f"shifting the series does not just shift mu (trial {trial})")
        h = ref["approx_half_life"](xs, 1.0)
        if h < a[2]:
            fails.append(f"shortcut half-life {h} is below the exact {a[2]} (trial {trial})")
    return fails
