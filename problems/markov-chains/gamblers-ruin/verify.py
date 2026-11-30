"""Independent oracle for gambler's ruin: solve the first-step equations as linear systems, exactly.

For 0 < k < n:  x_k = c + p x_{k+1} + (1 - p) x_{k-1},  with x_0, x_n given:
- win probability: c = 0, x_0 = 0, x_n = 1;
- duration: c = 1, x_0 = x_n = 0.
The tridiagonal system is solved by the Thomas algorithm in exact fractions (p is an exact binary fraction), so p
within 1e-9 of 1/2 needs no special care, and no closed form or fair-case formula is used.
"""
from fractions import Fraction as F


def _solve(n, p, c, left, right):
    p = F(p)
    q = 1 - p
    m = n - 1                                   # unknowns x_1 .. x_{n-1}
    if m <= 0:
        return {0: left, n: right}
    lower, diag, upper, rhs = [-q] * m, [F(1)] * m, [-p] * m, [F(c)] * m
    rhs[0] += q * left
    rhs[-1] += p * right
    for k in range(1, m):
        if diag[k - 1] == 0:
            raise ZeroDivisionError
        w = lower[k] / diag[k - 1]
        diag[k] -= w * upper[k - 1]
        rhs[k] -= w * rhs[k - 1]
    x = [F(0)] * m
    x[-1] = rhs[-1] / diag[-1]
    for k in range(m - 2, -1, -1):
        x[k] = (rhs[k] - upper[k] * x[k + 1]) / diag[k]
    out = {0: left, n: right}
    out.update({k + 1: v for k, v in enumerate(x)})
    return out


def win_prob(i, n, p):
    return float(_solve(n, p, 0, F(0), F(1))[i])


def expected_duration(i, n, p):
    return float(_solve(n, p, 1, F(0), F(0))[i])
