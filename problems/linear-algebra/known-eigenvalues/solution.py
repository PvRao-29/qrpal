"""Eigenvalues you can write down without an algorithm.

2x2 symmetric [[a, b], [b, d]]: the eigenvalues sum to the trace a + d and multiply to the determinant
a d - b^2, so they are the roots of t^2 - (a + d) t + (a d - b^2):

    (a + d)/2  +-  sqrt(((a - d)/2)^2 + b^2)

Rank one, v v': (v v') v = (v'v) v, and (v v') x = 0 for every x orthogonal to v. Eigenvalues |v|^2, 0, ..., 0.

Equicorrelation, (1 - rho) I + rho J with J = 1 1' (rank one, eigenvalues n, 0, ..., 0). Adding a multiple of
the identity shifts every eigenvalue, so the spectrum is

    1 + (n - 1) rho   (eigenvector 1, the "market"),        1 - rho   (n - 1 times, long-short directions)

Sorting matters: for rho < 0 the single eigenvalue is the smallest, not the largest. The matrix is a valid
correlation matrix iff both are >= 0, i.e. -1/(n - 1) <= rho <= 1, which gives min_equicorrelation.

Functions of a matrix: if A x = l x then A^-1 x = (1/l) x and (A^-1 + c I) x = (1/l + c) x. Same eigenvectors,
eigenvalues 1/l + c, re-sorted (inverting reverses the order of same-sign eigenvalues but not of mixed signs).

Time O(n log n) at most (the sort), space O(n).
"""
import math


def eigs_2x2(a: float, b: float, d: float) -> list:
    mid = (a + d) / 2
    rad = math.hypot((a - d) / 2, b)
    return [mid + rad, mid - rad]


def eigs_rank_one(v: list) -> list:
    return [float(sum(x * x for x in v))] + [0.0] * (len(v) - 1)


def eigs_equicorrelation(n: int, rho: float) -> list:
    return sorted([1.0 + (n - 1) * rho] + [1.0 - rho] * (n - 1), reverse=True)


def min_equicorrelation(n: int) -> float:
    return -1.0 / (n - 1)


def eigs_inverse_and_shift(eigs: list, c: float) -> list:
    return sorted((1.0 / l + c for l in eigs), reverse=True)
