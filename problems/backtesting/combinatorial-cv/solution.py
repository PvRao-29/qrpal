"""Combinatorial purged cross-validation (CPCV): splits, paths and purging.

Cut 0..n-1 into `groups` contiguous groups (the first n % groups are one longer) and test on every choice of k
of them: C(groups, k) splits. A given group is in the test set of C(groups - 1, k - 1) splits (choose its k - 1
companions), so every group gets that many out-of-sample predictions. One backtest path needs exactly one
prediction per group, so the predictions can be dealt out into

    paths = k * C(groups, k) / groups = C(groups - 1, k - 1)

complete paths. For each split the test set is a union of groups; adjacent groups are merged into one half-open
range, and the training set is the complement.

Purging, with the same overlap rule as the walk-forward problem (label windows [i, i + h], so i and j overlap iff
|i - j| <= h): around a test range [a, b) the training indices [a - h, a) and [b, b + h) go. In terms of training
ranges: a training range [c, d) loses h points at its left end if a test range ends at c (c > 0) and h points at
its right end if a test range starts at d (d < n); it disappears if nothing is left.

Time and space O(C(groups, k) * groups), the size of the output.
"""
from itertools import combinations
from math import comb


def n_splits(groups, k):
    return comb(groups, k)


def n_paths(groups, k):
    return comb(groups - 1, k - 1)


def _bounds(n, groups):
    base, extra = divmod(n, groups)
    out, a = [], 0
    for g in range(groups):
        b = a + base + (1 if g < extra else 0)
        out.append((a, b))
        a = b
    return out


def _merge(ranges):
    out = []
    for a, b in ranges:
        if out and out[-1][1] == a:
            out[-1][1] = b
        else:
            out.append([a, b])
    return out


def cpcv_purged(n, groups, k, horizon):
    bounds = _bounds(n, groups)
    result = []
    for combo in combinations(range(groups), k):
        chosen = set(combo)
        test = _merge(bounds[g] for g in combo)
        train = []
        for c, d in _merge(bounds[g] for g in range(groups) if g not in chosen):
            if c > 0:
                c += horizon
            if d < n:
                d -= horizon
            if c < d:
                train.append([c, d])
        result.append([test, train])
    return result


def cpcv_splits(n, groups, k):
    return cpcv_purged(n, groups, k, 0)
