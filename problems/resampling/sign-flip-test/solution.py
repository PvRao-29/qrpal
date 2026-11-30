"""Exact sign-flip (paired permutation) tests.

Under the null each paired difference is symmetric about 0, independently, so given the magnitudes |d_i| all
2^n sign patterns are equally likely. Work in integer cents a_i = round(100 |d_i|) so ties are exact.

One-sided, statistic sum(s_i a_i). Write F for the set of flipped (negative) signs: sum(s_i a_i) = A - 2 X_F with
A = sum a_i and X_F = sum_{i in F} a_i. The observed value is A - 2 N, N = sum of the negative differences'
magnitudes. So "at least as large as observed" is "X_F <= N": count subsets of the magnitudes with sum <= N.
Two-sided: |A - 2X| >= |A - 2N|  <=>  X <= min(N, A - N) or X >= max(N, A - N).

Subset-sum counts by dynamic programming over the values: count[s] = number of subsets with sum s, updated by
count'[s] = count[s] + count[s - a]. A zero difference doubles every count and leaves the p-value unchanged.

Signed rank (Wilcoxon): drop zeros, rank the magnitudes 1..m with midranks for ties, W+ = sum of the ranks of the
positive differences; under the null W+ is the sum of a uniformly random subset of the ranks. Doubled ranks are
integers, so the same subset-sum count gives P(W+ >= observed).

Time O(n S) with S = sum of the (integer) magnitudes, space O(S). Exact integer counts, one division at the end.
"""
from operator import add


def _cents(diffs):
    return [round(abs(d) * 100) for d in diffs], [d < 0 for d in diffs]


def _subset_counts(vals):
    """counts[s] = number of subsets of vals (a list of non-negative ints) with sum s."""
    counts = [1] + [0] * sum(vals)
    top = 0
    for a in vals:
        if a == 0:
            counts = [2 * c for c in counts]
            continue
        top += a
        shifted = [0] * a + counts[:top + 1 - a]
        counts[:top + 1] = list(map(add, counts[:top + 1], shifted))
    return counts


def sign_flip_p_value(diffs):
    a, neg = _cents(diffs)
    n_obs = sum(x for x, g in zip(a, neg) if g)
    counts = _subset_counts(a)
    return sum(counts[:n_obs + 1]) / 2 ** len(a)


def sign_flip_p_value_two_sided(diffs):
    a, neg = _cents(diffs)
    total = sum(a)
    n_obs = sum(x for x, g in zip(a, neg) if g)
    lo, hi = min(n_obs, total - n_obs), max(n_obs, total - n_obs)
    if lo == hi:
        return 1.0
    counts = _subset_counts(a)
    return (sum(counts[:lo + 1]) + sum(counts[hi:])) / 2 ** len(a)


def signed_rank_p_value(diffs):
    nz = [d for d in diffs if round(abs(d) * 100) != 0]
    m = len(nz)
    if m == 0:
        return 1.0
    mags = sorted(range(m), key=lambda i: abs(nz[i]))
    rank2 = [0] * m                       # twice the midrank
    i = 0
    while i < m:
        j = i
        while j + 1 < m and round(abs(nz[mags[j + 1]]) * 100) == round(abs(nz[mags[i]]) * 100):
            j += 1
        for k in range(i, j + 1):
            rank2[mags[k]] = i + j + 2    # midrank (i+1 + j+1)/2, doubled
        i = j + 1
    w = sum(r for r, d in zip(rank2, nz) if d > 0)
    counts = _subset_counts(rank2)
    return sum(counts[w:]) / 2 ** m
