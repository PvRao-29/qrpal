"""Independent oracle for root-finding.

- newton_steps: Newton's iteration in 80-digit decimals with f and f' evaluated as explicit power sums from the
  coefficients and their derivative (no Horner); a derivative that is exactly zero (which happens at exact points
  such as 0) returns None;
- bisect: return the root itself, found by bisection to 1e-40 in decimals (the problem accepts anything within tol
  of the root); no sign change at the ends (decided exactly) returns None;
- newton_sqrt: x <- (x + a / x) / 2 in exact fractions.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _d(x):
    return D(repr(float(x))) if isinstance(x, float) else D(x)


def _pw(x, k):
    return D(1) if k == 0 else x ** k          # Decimal refuses 0 ** 0


def _poly(coeffs, x):
    n = len(coeffs) - 1
    f = sum(_d(c) * _pw(x, n - i) for i, c in enumerate(coeffs))
    fp = sum(_d(c) * (n - i) * _pw(x, n - i - 1) for i, c in enumerate(coeffs) if n - i >= 1)
    return f, fp


def newton_steps(coeffs, x0, steps):
    with localcontext() as c:
        c.prec = 80
        x = _d(x0)
        for _ in range(steps):
            f, fp = _poly(coeffs, x)
            if fp == 0:
                return None
            x = x - f / fp
        return float(x)


def bisect(coeffs, lo, hi, tol):
    fq = lambda x: sum(F(c) * F(x) ** (len(coeffs) - 1 - i) for i, c in enumerate(coeffs))
    flo, fhi = fq(lo), fq(hi)
    if (flo > 0) == (fhi > 0):
        return None
    with localcontext() as c:
        c.prec = 60
        a, b = _d(lo), _d(hi)
        sa = flo > 0
        while b - a > D("1e-40"):
            m = (a + b) / 2
            fm = _poly(coeffs, m)[0]
            if fm == 0:
                return float(m)
            if (fm > 0) == sa:
                a = m
            else:
                b = m
        return float((a + b) / 2)


def newton_sqrt(a, steps):
    a = F(a)
    x = a
    for _ in range(steps):
        x = (x + a / x) / 2
    return float(x)
