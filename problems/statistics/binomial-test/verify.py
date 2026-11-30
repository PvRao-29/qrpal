"""Independent oracle for the exact binomial test: every pmf value as an exact Fraction (math.comb times exact
powers of the float p0, which is itself an exact binary fraction), the tie rule applied exactly, the kept
probabilities summed exactly and rounded once at the end. No logarithms and no floating-point underflow.
The z-test is checked against the normal tail from a numerically integrated density instead of erfc."""
import math
from fractions import Fraction


def p_value(n, k, p0):
    p = Fraction(p0)
    pmf = [math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(n + 1)]
    cut = pmf[k] * (1 + Fraction(1, 10 ** 7))
    return float(min(Fraction(1), sum(f for f in pmf if f <= cut)))


def _upper_tail(z, steps=20000):
    """P(Z > z) for z >= 0: Simpson's rule on the standard normal density over [z, z + 12]."""
    a, b = z, z + 12.0
    h = (b - a) / steps
    f = lambda x: math.exp(-x * x / 2) / math.sqrt(2 * math.pi)
    s = f(a) + f(b) + sum((4 if i % 2 else 2) * f(a + i * h) for i in range(1, steps))
    return s * h / 3


def z_test_p_value(n, k, p0):
    z = abs(k - n * p0) / math.sqrt(n * p0 * (1 - p0))
    return 2 * _upper_tail(z)
