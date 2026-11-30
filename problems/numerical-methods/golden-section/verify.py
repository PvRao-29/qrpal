"""Independent oracle for golden-section.

- golden_bracket: the same rule in 50-digit decimals, but written the economical way: each step reuses the
  surviving interior point and evaluates only one new one (exactly equal to the recomputed point in exact
  arithmetic because g^2 = 1 - g), with the polynomial evaluated as a power sum;
- golden_iterations: multiply the width by g in 50-digit decimals until it is at most tol, counting the steps;
- precise_minimiser: golden-section search on f itself (not on f'), in 60-digit decimals, down to a bracket of
  width 1e-28; f-comparisons in 60 digits locate a minimum to about 1e-30.
"""
from decimal import Decimal as D, localcontext


def _p(coeffs, x):
    n = len(coeffs) - 1
    return sum(D(c) * (x ** (n - i) if n - i else 1) for i, c in enumerate(coeffs))


def golden_bracket(coeffs, a, b, n):
    with localcontext() as ctx:
        ctx.prec = 50
        g = (D(5).sqrt() - 1) / 2
        a, b = D(a), D(b)
        if n == 0:
            return [float(a), float(b)]
        c, d = b - g * (b - a), a + g * (b - a)
        fc, fd = _p(coeffs, c), _p(coeffs, d)
        for _ in range(n - 1):
            if fc < fd:
                b, d, fd = d, c, fc
                c = b - g * (b - a)
                fc = _p(coeffs, c)
            else:
                a, c, fc = c, d, fd
                d = a + g * (b - a)
                fd = _p(coeffs, d)
        if fc < fd:
            b = d
        else:
            a = c
        return [float(a), float(b)]


def golden_iterations(width, tol):
    with localcontext() as ctx:
        ctx.prec = 50
        g = (D(5).sqrt() - 1) / 2
        w, t, n = D(width), D(tol), 0
        while w > t:
            w *= g
            n += 1
        return n


def precise_minimiser(coeffs, a, b):
    with localcontext() as ctx:
        ctx.prec = 60
        g = (D(5).sqrt() - 1) / 2
        a, b = D(a), D(b)
        c, d = b - g * (b - a), a + g * (b - a)
        fc, fd = _p(coeffs, c), _p(coeffs, d)
        while b - a > D("1e-28"):
            if fc < fd:
                b, d, fd = d, c, fc
                c = b - g * (b - a)
                fc = _p(coeffs, c)
            else:
                a, c, fc = c, d, fd
                d = a + g * (b - a)
                fd = _p(coeffs, d)
        return float((a + b) / 2)


def check(ref):
    """After n steps the bracket has width g^n (b - a) and still contains the minimiser of a unimodal function."""
    import math
    import random
    rng = random.Random(10)
    g = (math.sqrt(5) - 1) / 2
    fails = []
    for _ in range(50):
        x0, a, b, n = rng.uniform(-1, 1), rng.uniform(-3, -1.5), rng.uniform(1.5, 3), rng.randint(0, 25)
        lo, hi = ref["golden_bracket"]([1.0, -2 * x0, x0 * x0], a, b, n)
        if abs((hi - lo) - (b - a) * g ** n) > 1e-9 * (b - a) or not lo - 1e-12 <= x0 <= hi + 1e-12:
            fails.append(f"bracket after {n} steps on [{a}, {b}] is [{lo}, {hi}] for a minimum at {x0}")
            break
    return fails
