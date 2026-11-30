"""Independent oracle for determinant, exact.

- det: the Leibniz expansion over all n! permutations (with their signs) for n <= 7, fraction-free Bareiss
  elimination beyond; entries read as the decimals they are written as;
- det_shifted_ones: build a I + b 11' itself and take its exact determinant (n <= 40), not the closed form.
"""
from fractions import Fraction as F
from itertools import permutations


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _sign(p):
    s, seen = 1, [False] * len(p)
    for i in range(len(p)):
        if not seen[i]:
            j, length = i, 0
            while not seen[j]:
                seen[j], j, length = True, p[j], length + 1
            s *= -1 if length % 2 == 0 else 1
    return s


def _bareiss(M):
    M = [row[:] for row in M]
    n, sign, prev = len(M), 1, F(1)
    for k in range(n - 1):
        if M[k][k] == 0:
            sw = next((r for r in range(k + 1, n) if M[r][k] != 0), None)
            if sw is None:
                return F(0)
            M[k], M[sw] = M[sw], M[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                M[i][j] = (M[i][j] * M[k][k] - M[i][k] * M[k][j]) / prev
        prev = M[k][k]
    return sign * M[n - 1][n - 1]


def det(A):
    M = [[_q(v) for v in row] for row in A]
    n = len(M)
    if n <= 7:
        total = F(0)
        for p in permutations(range(n)):
            term = F(_sign(p))
            for i in range(n):
                term *= M[i][p[i]]
                if term == 0:
                    break
            total += term
        return float(total)
    return float(_bareiss(M))


def det_shifted_ones(n, a, b):
    a, b = _q(a), _q(b)
    return float(_bareiss([[a * (i == j) + b for j in range(n)] for i in range(n)]))


def covers(t):
    return t["call"] == "det" or t["args"][0] <= 40
