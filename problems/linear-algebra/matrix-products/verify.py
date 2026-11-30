"""Independent oracle for matrix-products, in exact fractions.

- matmul: row i of AB as a combination of the rows of B with weights from row i of A (the reference takes row-by-
  column dot products);
- trace_of_product: tr(AB) computed as tr(BA), from the full product BA (cyclicity);
- quadratic_form: the double sum over all i, j of A_ij x_i x_j.
"""
from fractions import Fraction as F


def _out(x):
    return float(x)


def matmul(A, B):
    if len(A[0]) != len(B):
        return None
    out = []
    for row in A:
        acc = [F(0)] * len(B[0])
        for a, brow in zip(row, B):
            acc = [s + F(a) * F(b) for s, b in zip(acc, brow)]
        out.append([_out(v) for v in acc])
    return out


def transpose(A):
    return [[A[i][j] for i in range(len(A))] for j in range(len(A[0]))]


def trace(A):
    return _out(sum(F(A[i][i]) for i in range(len(A))))


def trace_of_product(A, B):
    BA = [[sum(F(B[i][k]) * F(A[k][j]) for k in range(len(A))) for j in range(len(A[0]))] for i in range(len(B))]
    return _out(sum(BA[i][i] for i in range(len(BA))))


def quadratic_form(A, x):
    n = len(x)
    return _out(sum(F(A[i][j]) * F(x[i]) * F(x[j]) for i in range(n) for j in range(n)))
