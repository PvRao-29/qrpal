"""First principal component by power iteration.

For a symmetric PSD matrix A = sum_i l_i q_i q_i' (l_1 >= l_2 >= ... >= 0), the maximum of x'Ax over unit
vectors is l_1, attained at q_1. Write the start as x_0 = sum_i c_i q_i. Then

    A^k x_0 = sum_i c_i l_i^k q_i = l_1^k ( c_1 q_1 + sum_{i>1} c_i (l_i / l_1)^k q_i )

so, as long as c_1 != 0, the normalised iterate turns into q_1 with an error that shrinks like (l_2 / l_1)^k.
The Rayleigh quotient x'Ax of a unit vector that is eps away from q_1 is within eps^2 of l_1, so the eigenvalue
converges twice as fast as the vector.

  * start: a seeded random vector (an all-ones or e_1 start can be exactly orthogonal to q_1 and then never
    finds it);
  * stop: when a step moves the unit vector by less than 1e-13;
  * A x = 0 (the zero matrix): the top eigenvalue is 0.

explained_variance = l_1 / trace(A), because trace(A) = sum of the eigenvalues = total variance.
Sign rule for the eigenvector: flip it so that its entry of largest absolute value is positive.

Time O(n^2) per iteration, about log(1e-13) / log(l_2 / l_1) iterations. Space O(n).
"""
import math
import random


def _power_iteration(A):
    """(top eigenvalue, unit top eigenvector) of a symmetric PSD matrix."""
    n = len(A)
    rng = random.Random(0)
    x = [rng.gauss(0.0, 1.0) for _ in range(n)]
    norm = math.sqrt(sum(v * v for v in x))
    x = [v / norm for v in x]
    for _ in range(100000):
        y = [sum(a * v for a, v in zip(row, x)) for row in A]
        norm = math.sqrt(sum(v * v for v in y))
        if norm == 0.0:
            return 0.0, x
        y = [v / norm for v in y]
        step = math.sqrt(sum((u - v) ** 2 for u, v in zip(x, y)))
        x = y
        if step < 1e-13:
            break
    Ax = [sum(a * v for a, v in zip(row, x)) for row in A]
    return sum(u * v for u, v in zip(x, Ax)), x


def top_eigenvalue(A) -> float:
    return _power_iteration(A)[0]


def explained_variance(A):
    total = sum(A[i][i] for i in range(len(A)))
    if total <= 0.0:
        return None
    return top_eigenvalue(A) / total


def top_eigenvector(A) -> list:
    x = _power_iteration(A)[1]
    big = max(x, key=abs)
    return [v / math.copysign(1.0, big) for v in x]
