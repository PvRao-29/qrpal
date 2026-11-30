"""Independent oracle for projection: an exact orthogonal basis instead of the normal equations.

Gram-Schmidt on the columns of A in exact fractions (no normalisation, so no square roots): q_1, ..., q_n span the
column space and are mutually orthogonal. Then
    projection = sum_k (y . q_k / q_k . q_k) q_k,   H_ii = sum_k q_k[i]^2 / (q_k . q_k),
and the residual norm is the square root (40 digits) of the exact squared residual.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _basis(A):
    cols = [[_q(row[j]) for row in A] for j in range(len(A[0]))]
    dot = lambda u, v: sum(a * b for a, b in zip(u, v))
    Q = []
    for c in cols:
        v = c[:]
        for q in Q:
            f = dot(v, q) / dot(q, q)
            v = [a - f * b for a, b in zip(v, q)]
        Q.append(v)
    return Q, dot


def _proj(A, y):
    Q, dot = _basis(A)
    Y = [_q(v) for v in y]
    p = [F(0)] * len(Y)
    for q in Q:
        f = dot(Y, q) / dot(q, q)
        p = [a + f * b for a, b in zip(p, q)]
    return p, Y


def project(A, y):
    return [float(v) for v in _proj(A, y)[0]]


def residual_norm(A, y):
    p, Y = _proj(A, y)
    r2 = sum((a - b) ** 2 for a, b in zip(Y, p))
    with localcontext() as c:
        c.prec = 40
        return float(D(r2.numerator).sqrt() / D(r2.denominator).sqrt())


def leverage(A):
    Q, dot = _basis(A)
    norms = [dot(q, q) for q in Q]
    return [float(sum(q[i] ** 2 / nq for q, nq in zip(Q, norms))) for i in range(len(A))]
