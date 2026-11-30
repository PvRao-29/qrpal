"""Independent oracle for uniform-sum, in exact fractions.

- expected_draws: the renewal equation m(x) = 1 + integral_0^x m(t) dt (condition on the first draw), solved by
  Picard iteration on exact polynomials (60 rounds), then evaluated at x;
- prob_sum_below: the density of a sum of n uniforms as exact piecewise polynomials on [j, j+1], built by repeated
  convolution f_n(s) = integral_{s-1}^{s} f_{n-1}(t) dt, then integrated from 0 to x.
Polynomials are coefficient lists [c0, c1, ...] in the variable itself (not shifted).
"""
from fractions import Fraction as F


def _integ(c):                          # antiderivative with zero constant
    return [F(0)] + [a / (i + 1) for i, a in enumerate(c)]


def _ev(c, x):
    return sum(a * x ** i for i, a in enumerate(c))


def expected_draws(x):
    m = [F(1)]
    for _ in range(60):
        m = _integ(m)
        m[0] += 1
    return float(_ev(m, F(x)))


def _shift(c, d):
    """Coefficients of c(s - d) as a polynomial in s."""
    from math import comb
    out = [F(0)] * len(c)
    for i, a in enumerate(c):
        for j in range(i + 1):
            out[j] += a * comb(i, j) * (-d) ** (i - j)
    return out


def _sum_density(n):
    pieces = {0: [F(1)]}                 # f_1 = 1 on [0, 1]
    for m in range(2, n + 1):
        new = {}
        for j in range(m):               # f_m on [j, j+1]: integral over t in [s-1, s] of f_{m-1}(t)
            # split at the integer j: t in [s-1, j] uses piece j-1, t in [j, s] uses piece j
            acc = [F(0)]
            if j in pieces:              # integral_j^s f(t) dt
                P = _integ(pieces[j])
                acc = _padd(acc, _padd(P, [-_ev(P, F(j))]))
            if j - 1 in pieces:          # integral_{s-1}^j f(t) dt = P(j) - P(s - 1)
                P = _integ(pieces[j - 1])
                acc = _padd(acc, _padd([_ev(P, F(j))], [-a for a in _shift(P, 1)]))
            new[j] = acc
        pieces = new
    return pieces


def _padd(a, b):
    n = max(len(a), len(b))
    return [(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)]


def prob_sum_below(n, x):
    x = F(x)
    if x <= 0:
        return 0.0
    if x >= n:
        return 1.0
    pieces, total = _sum_density(n), F(0)
    for j, c in pieces.items():
        lo, hi = F(j), min(F(j + 1), x)
        if hi > lo:
            P = _integ(c)
            total += _ev(P, hi) - _ev(P, lo)
    return float(total)
