"""Mountain ranges (Dyck paths): Catalan numbers, returns and peaks.

mountains: all C(2n, n) arrangements, minus the bad ones. A bad path touches level -1; reflecting its part before
the first touch maps it one-to-one to a path from -2 to 0, i.e. one with n+1 D's and n-1 U's: C(2n, n+1) of them.
So C_n = C(2n, n) - C(2n, n+1) = C(2n, n) / (n + 1).

mountains_with_returns: a range with k returns is k primitive ranges in a row, each of the form U (range) D. Delete
the k returning D's: what is left is a path of length 2n - k starting with U and ending at height k, whose every
prefix after the first step is at height >= 1 (each U that opened a primitive piece raises the floor for good).
Conversely each such path is the image of exactly one range (re-insert a D after the last visit to each level).
Paths of length m = 2n - k with all partial sums positive and final height k are counted by the ballot theorem:
    (k / m) C(m, n) = k / (2n - k) * C(2n - k, n).

mountains_with_peaks (Narayana numbers): a range with k peaks is U^a1 D^b1 U^a2 D^b2 ... U^ak D^bk with all runs
non-empty. Record the partial sums A_j = a_1 + ... + a_j and B_j = b_1 + ... + b_j for j < k: two (k-1)-subsets
of {1, ..., n-1}, and the path stays >= 0 iff B_j <= A_j for every j. Pairs of subsets with that domination are
pairs of non-crossing lattice paths, counted by a 2x2 Lindstrom-Gessel-Viennot determinant:
    C(n-1, k-1)^2 - C(n-1, k) C(n-1, k-2) = C(n, k) C(n, k-1) / n.

Time: one or two binomial coefficients, O(n) big-integer multiplications; space O(1).
"""
import math


def mountains(n):
    return math.comb(2 * n, n) // (n + 1)


def mountains_with_returns(n, k):
    if n == 0:
        return 1 if k == 0 else 0
    if k < 1 or k > n:
        return 0
    m = 2 * n - k
    return k * math.comb(m, n) // m


def mountains_with_peaks(n, k):
    if n == 0:
        return 1 if k == 0 else 0
    if k < 1 or k > n:
        return 0
    return math.comb(n, k) * math.comb(n, k - 1) // n
