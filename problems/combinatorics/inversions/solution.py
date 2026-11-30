"""Permutations by number of inversions (Mahonian numbers).

Insert the values one at a time: placing value i into a permutation of 1..i-1 (in any of the i gaps) creates j new
inversions, where j = 0..i-1 is the number of smaller values to its right, each j exactly once. So
    I_n(k) = sum_{j=0}^{min(k, n-1)} I_{n-1}(k - j),    generating function prod_{i=1}^{n} (1 + x + ... + x^{i-1}),
and the window sum is a difference of prefix sums: O(n k) for the counts up to k.

Probability of at most k inversions: (sum_{j <= k} I_n(j)) / n!, exact integers divided once.

Mean and variance: the inversion count is a sum of pieces J_i (the number of new inversions created when value i
is inserted), J_i uniform on 0..i-1 and independent across i (the insertion
positions of a uniform permutation are independent uniforms). E J_i = (i-1)/2, Var J_i = (i^2 - 1)/12. Summing:
    mean = n(n-1)/4,   variance = sum_{i=1}^{n} (i^2 - 1)/12 = n(n-1)(2n+5)/72.

Time O(n k) big-integer additions; space O(k).
"""
import math
from fractions import Fraction


def _counts(n, kmax):
    row = [1] + [0] * kmax                  # n = 0 (and 1): only zero inversions
    for i in range(2, n + 1):
        pre = [0]
        for v in row:
            pre.append(pre[-1] + v)
        row = [pre[k + 1] - pre[max(0, k - i + 1)] for k in range(kmax + 1)]
    return row


def inversion_count(n, k):
    if k < 0 or k > n * (n - 1) // 2:
        return 0
    return _counts(n, k)[k]


def prob_at_most_inversions(n, k):
    if k < 0:
        return 0.0
    top = n * (n - 1) // 2
    if k >= top:
        return 1.0
    return float(Fraction(sum(_counts(n, k)), math.factorial(n)))


def inversion_mean_var(n):
    return [n * (n - 1) / 4, n * (n - 1) * (2 * n + 5) / 72]
