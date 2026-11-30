"""Matrix product, transpose, trace, and two scalars that do not need a matrix.

(AB)_ij = sum_k A_ik B_kj: row i of A dotted with column j of B, defined when A is m x n and B is n x p.

Trace of a product. The diagonal entries of AB are (AB)_ii = sum_k A_ik B_ki, so

    tr(AB) = sum_i sum_k A_ik B_ki

which pairs every entry of A with the mirrored entry of B: m n multiplications, and no m x m matrix. The same
double sum read in the other order is tr(BA), which is why the trace is cyclic.

Quadratic form. x' A x = sum_i x_i (A x)_i = sum_i sum_j A_ij x_i x_j: one pass over A, nothing stored beyond
a running sum.

Time: matmul O(m n p), transpose O(m n), trace O(n), trace_of_product O(m n), quadratic_form O(n^2).
Space: the size of the output.
"""


def matmul(A, B):
    if len(A[0]) != len(B):
        return None
    cols = list(zip(*B))
    return [[sum(a * b for a, b in zip(row, col)) for col in cols] for row in A]


def transpose(A):
    return [list(col) for col in zip(*A)]


def trace(A) -> float:
    return sum(A[i][i] for i in range(len(A)))


def trace_of_product(A, B) -> float:
    total = 0
    for i, row in enumerate(A):
        for k, a in enumerate(row):
            total += a * B[k][i]
    return total


def quadratic_form(A, x) -> float:
    total = 0
    for xi, row in zip(x, A):
        total += xi * sum(a * xj for a, xj in zip(row, x))
    return total
