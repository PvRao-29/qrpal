"""Independent oracle for Breeden-Litzenberger, in exact rational arithmetic.

No divided-difference formulas: for each interior strike the quadratic a + b K + c K^2 through the three quotes is
found by solving the 3x3 Vandermonde system by Gaussian elimination over fractions.Fraction (floats taken at their
exact binary values); then C'' = 2c and C'(K_i) = b + 2c K_i. The factor e^{rT} is applied in 40-digit decimals.
The follow-up sums the butterfly strip in fractions. check() tests that Black-Scholes quotes on a fine even grid give
a density that integrates to about one, and that the tail estimate is decreasing."""
import math
from fractions import Fraction as Fr
from decimal import Decimal, localcontext, Context


def _quad(xs, ys):
    A = [[Fr(1), x, x * x, y] for x, y in zip(xs, ys)]
    for c in range(3):
        p = max(range(c, 3), key=lambda i: abs(A[i][c]))
        A[c], A[p] = A[p], A[c]
        for i in range(3):
            if i != c:
                f = A[i][c] / A[c][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[c])]
    return [A[i][3] / A[i][i] for i in range(3)]


def _derivs(strikes, calls):
    K = [Fr(k) for k in strikes]
    C = [Fr(c) for c in calls]
    out = []
    for i in range(1, len(K) - 1):
        a, b, c = _quad(K[i - 1:i + 2], C[i - 1:i + 2])
        out.append((b + 2 * c * K[i], 2 * c))
    return out


def _g(r, T):
    with localcontext(Context(prec=40)):
        return (Decimal(r) * Decimal(T)).exp()


def _f(x, g):
    with localcontext(Context(prec=40)):
        return float(Decimal(x.numerator) / Decimal(x.denominator) * g)


def rn_density(strikes, calls, r, T):
    g = _g(r, T)
    return [_f(d2, g) for _, d2 in _derivs(strikes, calls)]


def rn_tail(strikes, calls, r, T):
    g = _g(r, T)
    return [_f(-d1, g) for d1, _ in _derivs(strikes, calls)]


def price_payoff(strikes, calls, r, T, values):
    K = [Fr(k) for k in strikes]
    tot = sum(Fr(v) * d2 * (K[i + 2] - K[i]) / 2 for i, (v, (_, d2)) in enumerate(zip(values, _derivs(strikes, calls))))
    return float(tot)          # e^{-rT} f_i = C''(K_i): the discount factors cancel


def check(ref):
    fails = []
    N = lambda x: 0.5 * math.erfc(-x / math.sqrt(2))
    ks = [10 + 0.5 * i for i in range(600)]
    sd = 0.3
    cs = [100 * N((math.log(100 / k) + sd * sd / 2) / sd) - k * N((math.log(100 / k) - sd * sd / 2) / sd) for k in ks]
    f = ref["rn_density"](ks, cs, 0.0, 1.0)
    mass = sum(x * 0.5 for x in f)
    if abs(mass - 1) > 1e-3:
        fails.append(f"density of Black-Scholes quotes integrates to {mass}")
    q = ref["rn_tail"](ks, cs, 0.0, 1.0)
    if any(b > a + 1e-12 for a, b in zip(q, q[1:])):
        fails.append("tail estimate is not decreasing for Black-Scholes quotes")
    return fails
