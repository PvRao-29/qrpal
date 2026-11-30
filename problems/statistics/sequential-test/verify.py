"""Independent oracle for Knowing When to Stop.

- sprt: the likelihood ratio itself, as an exact rational product of the per-flip factors p1/p0 and
  (1 - p1)/(1 - p0), compared exactly with A = (1 - beta)/alpha and B = beta/(1 - alpha). No logarithms; the
  reference keeps a floating-point running sum of logs.
- expected_sample_size: the statement defines Wald's approximation through two martingale facts, so they are
  implemented again, at 50 digits, with a different root finder: Newton's method on
  g(h) = p e^{hu} + (1 - p) e^{hd} - 1, started from the Brownian guess h = -2 drift / variance and kept on the
  correct side of zero. (tests.py pins the plain random-walk case from gambler's-ruin formulas.)
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def sprt(flips, p0, p1, alpha, beta):
    p0, p1, alpha, beta = F(p0), F(p1), F(alpha), F(beta)
    A, B = (1 - beta) / alpha, beta / (1 - alpha)
    head, tail = p1 / p0, (1 - p1) / (1 - p0)
    lam = F(1)
    for n, x in enumerate(flips, start=1):
        lam *= head if x else tail
        if lam >= A:
            return ["H1", n]
        if lam <= B:
            return ["H0", n]
    return ["continue", len(flips)]


def expected_sample_size(p0, p1, alpha, beta, p_true):
    with localcontext() as c:
        c.prec = 50
        p0, p1, alpha, beta, p = (D(repr(x)) for x in (p0, p1, alpha, beta, p_true))
        a, b = ((1 - beta) / alpha).ln(), (beta / (1 - alpha)).ln()
        u, d = (p1 / p0).ln(), ((1 - p1) / (1 - p0)).ln()
        drift = p * u + (1 - p) * d
        if abs(drift) < D("1e-12"):
            return None
        var = p * u * u + (1 - p) * d * d - drift * drift
        h = -2 * drift / var
        g = lambda h: p * (h * u).exp() + (1 - p) * (h * d).exp() - 1
        dg = lambda h: p * u * (h * u).exp() + (1 - p) * d * (h * d).exp()
        for _ in range(200):
            step = g(h) / dg(h)
            nh = h - step
            while nh * h <= 0:          # never jump onto the trivial root h = 0 or past it
                step /= 2
                nh = h - step
            h = nh
            if abs(step) < D("1e-40") * abs(h):
                break
        pi = (1 - (h * b).exp()) / ((h * a).exp() - (h * b).exp())
        return float((pi * a + (1 - pi) * b) / drift)


def check(ref):
    """At p_true = p0 the root is h = 1 and at p1 it is h = -1, so Wald's formulas give closed forms:
    pi = alpha (approximately, (1 - B)/(A - B)) at p0. Check E[N] at p0 against that closed form."""
    import math
    fails = []
    for p0, p1, al, be in [(0.5, 0.6, 0.05, 0.05), (0.3, 0.45, 0.01, 0.1), (0.2, 0.25, 0.05, 0.2)]:
        A, B = (1 - be) / al, be / (1 - al)
        a, b = math.log(A), math.log(B)
        u, d = math.log(p1 / p0), math.log((1 - p1) / (1 - p0))
        for p, h in ((p0, 1.0), (p1, -1.0)):
            pi = (1 - math.exp(h * b)) / (math.exp(h * a) - math.exp(h * b))
            want = (pi * a + (1 - pi) * b) / (p * u + (1 - p) * d)
            got = ref["expected_sample_size"](p0, p1, al, be, p)
            if abs(got - want) > 1e-7 * abs(want):
                fails.append(f"E[N] at p_true = {p} with h = {h:+g}: {got}, closed form {want}")
    return fails
