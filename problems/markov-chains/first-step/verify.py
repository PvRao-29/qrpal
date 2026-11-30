"""Independent oracle for first-step: no shortcuts.

- prob_before: sum the series P(A on round k, nothing before) = (1 - a - b)^k a, 60-digit decimals, until the
  remainder is below 1e-45;
- expected_until_both: E[N] = sum_k P(N > k), with N > k (k >= 1) exactly when the first k tosses are all heads or
  all tails, summed to convergence;
- expected_crossing: write the n first-step equations x_0 = 1 + x_1, x_k = 1 + p x_{k+1} + (1 - p) x_{k-1},
  x_n = 0, and solve the tridiagonal system exactly (Thomas algorithm, fractions), instead of the edge-by-edge
  recursion.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def prob_before(a, b):
    with localcontext() as c:
        c.prec = 60
        a, b = D(repr(a)), D(repr(b))
        none, total, alive = 1 - a - b, D(0), D(1)
        while alive > D("1e-45"):
            total += alive * a
            alive *= none
            if none == 0:
                break
        return float(total)


def expected_until_both(p):
    with localcontext() as c:
        c.prec = 60
        p = D(repr(p))
        q = 1 - p
        total, k, ph, qh = D(1), 1, p, q            # P(N > 0) = 1
        while ph + qh > D("1e-45"):
            total += ph + qh                         # P(N > k) for k >= 1
            ph, qh, k = ph * p, qh * q, k + 1
        return float(total)


def expected_crossing(n, p):
    p = F(p)
    q = 1 - p
    # unknowns x_0 .. x_{n-1} (x_n = 0). Row k: -q x_{k-1} + x_k - p x_{k+1} = 1; row 0: x_0 - x_1 = 1.
    lower = [F(0)] + [-q] * (n - 1)
    diag = [F(1)] * n
    upper = [F(-1)] + [-p] * (n - 2) + ([F(0)] if n >= 2 else [])
    upper = upper[:n]
    if n == 1:
        upper = [F(0)]                               # x_0 = 1 + x_1 with x_1 = x_n = 0
    rhs = [F(1)] * n
    for k in range(1, n):                            # forward elimination
        w = lower[k] / diag[k - 1]
        diag[k] -= w * upper[k - 1]
        rhs[k] -= w * rhs[k - 1]
    x = [F(0)] * n
    x[n - 1] = rhs[n - 1] / diag[n - 1]
    for k in range(n - 2, -1, -1):
        x[k] = (rhs[k] - upper[k] * x[k + 1]) / diag[k]
    return float(x[0])
