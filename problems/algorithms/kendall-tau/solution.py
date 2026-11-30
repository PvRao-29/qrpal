"""Kendall's tau in O(n log n) by counting inversions.

Sort the pairs by x. A pair of observations is discordant exactly when, in that order, their y values are out
of order: an inversion of the y sequence. Merge sort counts inversions for free: when an element of the right
half is merged ahead of the remaining elements of the left half, it is inverted with every one of them.

No ties:   C + D = n0 = n(n - 1)/2, so tau = (C - D)/n0 = 1 - 2D/n0.

Ties (tau-b, Knight's algorithm): sort by (x, y), so pairs tied in x are in ascending y and contribute no
inversion; count strict inversions only, so pairs tied in y contribute none either. Then D is still the
inversion count and, with
    n1 = pairs tied in x,  n2 = pairs tied in y,  n3 = pairs tied in both,
    C + D = n0 - n1 - n2 + n3,
    tau_b = (C - D) / sqrt((n0 - n1)(n0 - n2)).

Time O(n log n), extra space O(n).
"""
import math


def _sort_count(a):
    """Return (sorted copy of a, number of pairs i < j with a[i] > a[j])."""
    if len(a) < 2:
        return a, 0
    mid = len(a) // 2
    left, inv_left = _sort_count(a[:mid])
    right, inv_right = _sort_count(a[mid:])
    merged = []
    inv = inv_left + inv_right
    i = j = 0
    n_left, n_right = len(left), len(right)
    while i < n_left and j < n_right:
        if right[j] < left[i]:
            merged.append(right[j])
            j += 1
            inv += n_left - i                   # right[j] jumps ahead of everything still waiting on the left
        else:
            merged.append(left[i])
            i += 1
    merged += left[i:]
    merged += right[j:]
    return merged, inv


def _tied_pairs(sorted_values):
    """Number of pairs of equal values in a sorted list."""
    total, run = 0, 1
    for prev, cur in zip(sorted_values, sorted_values[1:]):
        if cur == prev:
            run += 1
        else:
            total += run * (run - 1) // 2
            run = 1
    return total + run * (run - 1) // 2


def kendall_tau(x, y):
    n = len(x)
    if n < 2:
        return None
    order = sorted(range(n), key=x.__getitem__)
    _, discordant = _sort_count([y[i] for i in order])
    n0 = n * (n - 1) // 2
    return (n0 - 2 * discordant) / n0


def kendall_tau_b(x, y):
    n = len(x)
    if n < 2:
        return None
    pairs = sorted(zip(x, y))
    n0 = n * (n - 1) // 2
    n1 = _tied_pairs([p[0] for p in pairs])
    n2 = _tied_pairs(sorted(y))
    n3 = _tied_pairs(pairs)
    if n1 == n0 or n2 == n0:                    # one of the variables is constant
        return None
    _, discordant = _sort_count([p[1] for p in pairs])
    concordant = n0 - n1 - n2 + n3 - discordant
    return (concordant - discordant) / math.sqrt((n0 - n1) * (n0 - n2))
