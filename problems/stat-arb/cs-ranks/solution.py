"""Cross-sectional ranks, rank weights and group demeaning.

average_ranks: sort the present values; a run of equal values occupying sorted positions i..j (1-based) all get the
average rank (i + j) / 2. Missing values (None) get None and do not count.
rank_weights: centre the ranks on their mean (n + 1) / 2 and divide by the sum of absolute centred ranks, so the
weights sum to 0 (dollar neutral) and their absolute values to 1 (unit gross). Missing names get 0. Undefined (None)
when every centred rank is 0 (fewer than two names, or all tied).
demean_by_group: subtract from each present value the mean of the present values in its group (industry
neutralisation); a group of one becomes 0.

Time O(n log n) for the ranks, O(n) for the demeaning. Space O(n).
"""
import math


def average_ranks(values):
    idx = sorted((i for i, v in enumerate(values) if v is not None), key=lambda i: values[i])
    ranks = [None] * len(values)
    a = 0
    while a < len(idx):
        b = a
        while b + 1 < len(idx) and values[idx[b + 1]] == values[idx[a]]:
            b += 1
        r = (a + b) / 2 + 1
        for k in range(a, b + 1):
            ranks[idx[k]] = r
        a = b + 1
    return ranks


def rank_weights(values):
    r = average_ranks(values)
    present = [v for v in r if v is not None]
    n = len(present)
    if n < 2:
        return None
    c = [None if v is None else v - (n + 1) / 2 for v in r]
    gross = math.fsum(abs(v) for v in c if v is not None)
    if gross == 0:
        return None
    return [0.0 if v is None else v / gross for v in c]


def demean_by_group(values, groups):
    sums, counts = {}, {}
    for v, g in zip(values, groups):
        if v is not None:
            sums.setdefault(g, []).append(v)
    means = {g: math.fsum(s) / len(s) for g, s in sums.items()}
    return [None if v is None else v - means[g] for v, g in zip(values, groups)]
