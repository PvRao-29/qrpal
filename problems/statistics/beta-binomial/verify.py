"""Independent oracle for the beta-binomial problem.

All three answers in exact rational arithmetic (fractions.Fraction; the float inputs are exact binary
fractions), rounded once at the end, so nothing overflows or underflows on the way. check() then tests the
order-statistic identity behind part (b) itself, against direct numerical integration of the Beta density,
and the symmetry P(p > 1/2) = 1/2 of a Beta(A, A) posterior at large A."""
import math
from fractions import Fraction


def posterior_mean(a, b, k, n):
    return float((Fraction(a) + k) / (Fraction(a) + Fraction(b) + n))


def prob_next_all_heads(a, b, k, n, m):
    A, B = Fraction(a) + k, Fraction(b) + n - k
    out = Fraction(1)
    for i in range(m):
        out *= (A + i) / (A + B + i)
    return float(out)


def credible_mass_above(a, b, k, n, x):
    A, B = a + k, b + n - k
    N = A + B - 1
    # x = p / q exactly. Every term C(N, j) p^j (q - p)^(N - j) / q^N shares the denominator q^N, so the sum is an
    # integer numerator over q^N: exact, and fast even for N in the thousands.
    X = Fraction(x)
    p, q = X.numerator, X.denominator
    num, c, pj, rest = 0, 1, 1, q - p
    for j in range(A):
        num += c * pj * rest ** (N - j)
        c = c * (N - j) // (j + 1)
        pj *= p
    return float(min(Fraction(1), Fraction(num, q ** N)))


def _beta_tail(A, B, x, steps=4000):
    """P(p > x) for p ~ Beta(A, B) by Simpson's rule on the density, normalised by integrating over [0, 1]."""
    lb = math.lgamma(A) + math.lgamma(B) - math.lgamma(A + B)
    f = lambda p: 0.0 if p <= 0 or p >= 1 else math.exp((A - 1) * math.log(p) + (B - 1) * math.log1p(-p) - lb)
    h = (1 - x) / steps
    return h / 3 * (f(x) + f(1) + sum((4 if i % 2 else 2) * f(x + i * h) for i in range(1, steps)))


def check(ref):
    fails = []
    for a, b, k, n, x in [(1, 1, 3, 10, 0.4), (2, 5, 7, 12, 0.5), (3, 3, 0, 4, 0.2), (10, 2, 30, 50, 0.7)]:
        A, B = a + k, b + n - k
        got, num = ref["credible_mass_above"](a, b, k, n, x), _beta_tail(A, B, x)
        if not math.isclose(got, num, rel_tol=1e-6, abs_tol=1e-9):
            fails.append(f"credible_mass_above{(a, b, k, n, x)} = {got}, numerical integration gives {num}")
    for a in (600, 2000, 5000):
        got = ref["credible_mass_above"](a, a, 10, 20, 0.5)
        if not math.isclose(got, 0.5, rel_tol=1e-9):
            fails.append(f"Beta({a + 10}, {a + 10}) should put exactly half its mass above 1/2, got {got}")
    return fails
