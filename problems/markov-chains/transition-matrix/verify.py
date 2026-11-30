"""Independent oracle for the transition matrix: matrix powers by repeated squaring.

- step: dist times P as an exact row-vector product in fractions;
- n_step: P^n by repeated squaring in exact fractions (the reference steps a distribution n times), read (i, j);
- two_state_n_step: P^n by repeated squaring in 60-digit decimals, for n up to 10^9 + 1, with no eigenvalue formula;
  60 digits keep the slow chain (a + b ~ 1e-9) and the nearly periodic one accurate.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _mul(A, B):
    n = len(A)
    return [[sum(A[i][k] * B[k][j] for k in range(n)) for j in range(n)] for i in range(n)]


def _pow(P, n, one, zero):
    m = len(P)
    R = [[one if i == j else zero for j in range(m)] for i in range(m)]
    while n:
        if n & 1:
            R = _mul(R, P)
        P = _mul(P, P)
        n >>= 1
    return R


def step(P, dist):
    m = len(P)
    return [float(sum(F(dist[s]) * F(P[s][t]) for s in range(m))) for t in range(m)]


def n_step(P, i, j, n):
    Q = [[F(x) for x in row] for row in P]
    return float(_pow(Q, n, F(1), F(0))[i][j])


def two_state_n_step(a, b, n):
    with localcontext() as c:
        c.prec = 60
        a, b = D(repr(a)), D(repr(b))
        R = _pow([[1 - a, a], [b, 1 - b]], n, D(1), D(0))
        return [[float(x) for x in row] for row in R]
