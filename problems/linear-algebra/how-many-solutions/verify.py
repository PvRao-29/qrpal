"""Independent oracle for how-many-solutions: rank by minors, counts by Rouche-Capelli.

The rank is the largest k for which some k x k minor has a non-zero determinant, found by brute force over row and
column subsets with exact determinants (entries read as the decimals they are written as). Then: no solution if
rank([A | b]) > rank(A); one if rank(A) = number of unknowns; infinitely many otherwise. Covers matrices up to 9
rows and 9 columns.
"""
from fractions import Fraction as F
from itertools import combinations


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _det(M):
    n = len(M)
    if n == 1:
        return M[0][0]
    total = F(0)
    for j in range(n):                       # Laplace expansion along the first row (k <= 9 here)
        if M[0][j] != 0:
            total += (-1) ** j * M[0][j] * _det([row[:j] + row[j + 1:] for row in M[1:]])
    return total


def _rank(M):
    m, n = len(M), len(M[0])
    for k in range(min(m, n), 0, -1):
        for rows in combinations(range(m), k):
            for cols in combinations(range(n), k):
                if _det([[M[i][j] for j in cols] for i in rows]) != 0:
                    return k
    return 0


def rank(A):
    return _rank([[_q(x) for x in row] for row in A])


def nullity(A):
    return len(A[0]) - rank(A)


def count_solutions(A, b):
    Aq = [[_q(x) for x in row] for row in A]
    ra = _rank(Aq)
    rab = _rank([row + [_q(bi)] for row, bi in zip(Aq, b)])
    if rab > ra:
        return "none"
    return "one" if ra == len(A[0]) else "infinite"


def covers(t):
    A = t["args"][0]
    return len(A) <= 9 and len(A[0]) <= 9
