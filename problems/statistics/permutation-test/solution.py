"""Exact permutation test for a difference in means, by counting subsets instead of enumerating them.

Pool the N = n_a + n_b values, with total T. A relabeling picks which n_a of them are called "a"; let S be
their sum. Then

    mean(a*) - mean(b*) = S / n_a - (T - S) / n_b = (N S - n_a T) / (n_a n_b),

which is increasing in S. So the one-sided event is S >= S_obs, and the two-sided event is
|N S - n_a T| >= |N S_obs - n_a T|, an exact comparison of integers.

Counting: ways[j][s] = number of ways to choose j of the values processed so far with sum s. Adding a value
v gives ways[j][s + v] += ways[j - 1][s], taking j downwards so each value is used at most once. Values are
shifted by their minimum to make every sum non-negative; the shift moves S and S_obs together and leaves
N S - n_a T unchanged. Counts are exact Python integers; one division at the end.

Time O(N * n_a * n_a * R) where R = max - min of the values, space O(n_a * n_a * R).
"""
import math


def _subset_counts(a, b):
    """(counts, s_obs, total): counts[s] = number of size-len(a) subsets of the pooled (shifted) values with sum s."""
    pooled = list(a) + list(b)
    lo = min(pooled)
    vals = [x - lo for x in pooled]
    n_a = len(a)
    top = sum(sorted(vals)[-n_a:])                      # the largest sum any n_a values can have
    ways = [[0] * (top + 1) for _ in range(n_a + 1)]
    ways[0][0] = 1
    for i, v in enumerate(vals):
        for j in range(min(i + 1, n_a), 0, -1):
            src, dst = ways[j - 1], ways[j]
            ways[j] = dst[:v] + [x + y for x, y in zip(dst[v:], src)]      # dst[s + v] += src[s]
    return ways[n_a], sum(vals[:n_a]), sum(vals)


def perm_p_value(a, b):
    counts, s_obs, _ = _subset_counts(a, b)
    return sum(counts[s_obs:]) / math.comb(len(a) + len(b), len(a))


def perm_p_value_two_sided(a, b):
    counts, s_obs, total = _subset_counts(a, b)
    n_a, n = len(a), len(a) + len(b)
    bar = abs(n * s_obs - n_a * total)
    hits = sum(c for s, c in enumerate(counts) if abs(n * s - n_a * total) >= bar)
    return hits / math.comb(n, n_a)
