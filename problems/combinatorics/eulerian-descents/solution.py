"""Permutations by descents (Eulerian numbers).

Insert n into a permutation of 1..n-1 with j descents. Placing n at the end or inside a descent (between a > b)
keeps the number of descents; placing it at the front or inside an ascent adds one. A permutation of n - 1 with j
descents has j + 1 "keep" slots (the end and the j descents) and n - 1 - j "add" slots. Hence
    A(n, k) = (k + 1) A(n - 1, k) + (n - k) A(n - 1, k - 1),     A(1, 0) = 1.

Excedances (follow-up), i with sigma(i) > i. Write sigma in cycle notation with each cycle starting at its largest
element and the cycles in increasing order of those largest elements, then erase the brackets (Foata's fundamental
transformation). This is a bijection onto all words, and the descents of the word sit exactly where sigma(i) < i.
Applied to sigma^{-1}, whose "sigma(i) < i" positions are sigma's excedances, it shows the excedance count has the
same distribution as the descent count: the same numbers.

Moments. D = sum of the n - 1 indicators "descent at i", each with probability 1/2. Adjacent indicators overlap:
P(descents at i and i + 1) = P(three values decreasing) = 1/6, so Cov = 1/6 - 1/4 = -1/12; non-adjacent ones are
independent. Var D = (n - 1)/4 - 2 (n - 2)/12 = (n + 1)/12 for n >= 2 (0 for n = 1).

Time O(n k) big-integer operations for one number (the row up to k); space O(k).
"""
import math
from fractions import Fraction


def _row(n, kmax):
    row = [1] + [0] * kmax                    # n = 1 (and n = 0 by convention)
    for m in range(2, n + 1):
        new = [0] * (kmax + 1)
        for k in range(min(kmax, m - 1) + 1):
            new[k] = (k + 1) * row[k] + ((m - k) * row[k - 1] if k else 0)
        row = new
    return row


def eulerian(n, k):
    if k < 0 or (n >= 1 and k > n - 1) or (n == 0 and k != 0):
        return 0
    return _row(n, k)[k]


def prob_at_most_descents(n, k):
    if k < 0:
        return 0.0
    if k >= n - 1:
        return 1.0
    return float(Fraction(sum(_row(n, k)), math.factorial(n)))


def descent_mean_var(n):
    if n < 2:
        return [0.0, 0.0]
    return [(n - 1) / 2, (n + 1) / 12]


def count_excedances(n, k):
    return eulerian(n, k)
