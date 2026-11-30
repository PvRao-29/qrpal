"""Stirling numbers of both kinds, surjections and Bell numbers, by "where does the last element go".

Second kind, S(n, k): partitions of {1..n} into k non-empty blocks. Element n is alone (a partition of the rest into
k - 1 blocks) or joins one of the k blocks of a partition of the rest:
    S(n, k) = S(n - 1, k - 1) + k S(n - 1, k).
First kind (unsigned), c(n, k): permutations of {1..n} with k cycles. Element n is a fixed point (k - 1 cycles on the
rest) or is inserted right after one of the n - 1 other elements in its cycle:
    c(n, k) = c(n - 1, k - 1) + (n - 1) c(n - 1, k).
Surjections onto k labelled boxes: a partition into k blocks, then a labelling of the blocks: k! S(n, k).
Bell numbers: B(n) = sum_k S(n, k).

Follow-up: the expected number of blocks of a uniform random partition of n. Partitions of {1..n+1} in which
n + 1 is not alone are in bijection with pairs (partition of {1..n}, the block n + 1 joins): sum_k k S(n, k) of
them; those in which n + 1 is alone number B(n). So sum_k k S(n, k) = B(n + 1) - B(n), and
    E[blocks] = B(n + 1) / B(n) - 1.
Computed as an exact ratio, then converted to a float.

Time O(n k) for one Stirling number (O(n^2) for a Bell number); space O(k).
"""
import math
from fractions import Fraction


def stirling2(n, k):
    if k < 0 or k > n:
        return 0
    row = [1] + [0] * k                 # S(0, j)
    for m in range(1, n + 1):
        for j in range(min(m, k), 0, -1):
            row[j] = row[j - 1] + j * row[j]
        row[0] = 0
    return row[k]


def stirling1(n, k):
    if k < 0 or k > n:
        return 0
    row = [1] + [0] * k
    for m in range(1, n + 1):
        for j in range(min(m, k), 0, -1):
            row[j] = row[j - 1] + (m - 1) * row[j]
        row[0] = 0
    return row[k]


def surjections(n, k):
    return math.factorial(k) * stirling2(n, k)


def _bell_row(n):
    row = [1] + [0] * n
    for m in range(1, n + 1):
        for j in range(m, 0, -1):
            row[j] = row[j - 1] + j * row[j]
        row[0] = 0
    return row


def bell(n):
    return sum(_bell_row(n))


def expected_blocks(n):
    return float(Fraction(bell(n + 1), bell(n)) - 1)
