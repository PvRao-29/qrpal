"""Independent oracle for simpson.

The grid values are exact (fractions for the polynomials, 50-digit decimals for the normal density). Simpson's rule
is never written with its 1-4-2-4-1 weights: it is obtained from two trapezoid rules by Richardson's identity
    S_n = (4 T_n - T_{n/2}) / 3,
which holds exactly for the composite rules.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _trap(f, a, b, n):
    h = (b - a) / n
    return h * (f(a) / 2 + sum(f(a + i * h) for i in range(1, n)) + f(b) / 2)


def _poly(coeffs):
    deg = len(coeffs) - 1
    return lambda x: sum(F(c) * x ** (deg - i) for i, c in enumerate(coeffs))


def trapezoid(coeffs, a, b, n):
    return float(_trap(_poly(coeffs), F(a), F(b), n))


def simpson(coeffs, a, b, n):
    if n < 2 or n % 2:
        return None
    f, A, B = _poly(coeffs), F(a), F(b)
    return float((4 * _trap(f, A, B, n) - _trap(f, A, B, n // 2)) / 3)


def normal_prob(a, b, n):
    if n < 2 or n % 2:
        return None
    with localcontext() as c:
        c.prec = 50
        root = (2 * D("3.14159265358979323846264338327950288419716939937510")).sqrt()
        f = lambda x: (-(x * x) / 2).exp() / root
        A, B = D(repr(float(a))), D(repr(float(b)))
        return float((4 * _trap(f, A, B, n) - _trap(f, A, B, n // 2)) / 3)
