"""Independent oracle for fast-recurrence.

- linear recurrence: a_n = r_0 a_0 + r_1 a_1 where r_0 + r_1 x = x^n mod (x^2 - c1 x - c2) (the polynomial,
  Kitamasa-style route: square-and-multiply on polynomials, reduced with x^2 = c1 x + c2), not 2x2 matrices;
  small n is also stepped directly as a cross-check of the method;
- Markov power: binary powering in 90-digit decimals with no renormalisation (the precision itself is the repair).
"""
from decimal import Decimal as D, localcontext


def _polymul(p, q, c1, c2, mod):
    a, b = p
    c, d = q                                    # (a + b x)(c + d x) = ac + (ad + bc) x + bd x^2
    x2 = b * d
    return ((a * c + x2 * c2) % mod, (a * d + b * c + x2 * c1) % mod)


def linear_recurrence(c1, c2, a0, a1, n, mod):
    if n < 2000:
        x, y = a0, a1
        for _ in range(n):
            x, y = y, c1 * y + c2 * x
        return x % mod
    r, base, e = (1 % mod, 0), (0, 1 % mod), n
    while e:
        if e & 1:
            r = _polymul(r, base, c1, c2, mod)
        base = _polymul(base, base, c1, c2, mod)
        e >>= 1
    return (r[0] * a0 + r[1] * a1) % mod


def markov_power(P, n):
    with localcontext() as ctx:
        ctx.prec = 90
        k = len(P)
        M = [[D(repr(float(v))) for v in row] for row in P]
        R = [[D(1) if i == j else D(0) for j in range(k)] for i in range(k)]
        mul = lambda A, B: [[sum(A[i][t] * B[t][j] for t in range(k)) for j in range(k)] for i in range(k)]
        while n:
            if n & 1:
                R = mul(R, M)
            M = mul(M, M)
            n >>= 1
        return [[float(v) for v in row] for row in R]
