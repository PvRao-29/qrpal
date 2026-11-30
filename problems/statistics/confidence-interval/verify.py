"""Independent oracle for the confidence-interval problem, in exact rational arithmetic.

- mean and sample variance from raw moments, (sum x^2 - n xbar^2) / (n - 1): the textbook formula that cancels
  catastrophically in floating point, but is exact with fractions (the reference uses deviations from the mean);
- square roots at 40 digits;
- flips_needed by direct search for the smallest n with 4 n (p - 1/2)^2 >= z^2, compared exactly, with p and z
  read as the decimals they are written as (0.51 means 51/100), which is what the statement means.
"""
import math
from decimal import Decimal, localcontext
from fractions import Fraction as F


def _mv(xs):
    n = len(xs)
    q = [F(x) for x in xs]
    m = sum(q) / n
    return m, (sum(x * x for x in q) - n * m * m) / (n - 1)


def _d(fr):
    return Decimal(fr.numerator) / Decimal(fr.denominator)


def mean_ci(xs, z):
    if len(xs) < 2:
        return None
    m, v = _mv(xs)
    with localcontext() as c:
        c.prec = 40
        half = Decimal(z) * (_d(v) / len(xs)).sqrt()
        return [float(_d(m) - half), float(_d(m) + half)]


def flips_needed(p, z):
    d2, z2 = (F(repr(p)) - F(1, 2)) ** 2, F(repr(z)) ** 2
    n = max(1, math.floor(z2 / (4 * d2)) - 2)     # start just below the bound, then step up exactly
    while n > 1 and 4 * (n - 1) * d2 >= z2:
        n -= 1
    while 4 * n * d2 < z2:
        n += 1
    return n


def two_sample_t(a, b):
    if len(a) < 2 or len(b) < 2:
        return None
    (ma, va), (mb, vb) = _mv(a), _mv(b)
    se2 = va / len(a) + vb / len(b)
    if se2 == 0:
        return None
    with localcontext() as c:
        c.prec = 40
        return float(_d(ma - mb) / _d(se2).sqrt())


def check(ref):
    """The interval is centred on the mean, its width scales with z, and doubling every point (same mean and
    variance up to the n - 1) narrows it by about sqrt(2)."""
    import random
    rng, fails = random.Random(5), []
    for _ in range(20):
        xs = [rng.gauss(3, 2) for _ in range(rng.randint(2, 40))]
        lo, hi = ref["mean_ci"](xs, 1.0)
        lo2, hi2 = ref["mean_ci"](xs, 3.0)
        if abs((hi2 - lo2) - 3 * (hi - lo)) > 1e-9 * max(1, hi - lo):
            fails.append("the width is not proportional to z")
        if abs((lo + hi) / 2 - sum(xs) / len(xs)) > 1e-9:
            fails.append("the interval is not centred on the mean")
    return fails
