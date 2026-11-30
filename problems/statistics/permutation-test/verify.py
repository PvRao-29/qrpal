"""Independent oracle for the exact permutation test.

The reference runs a 0/1 knapsack DP over the pooled values one element at a time and reduces "difference in
means at least the observed one" to a threshold on the a-sum. This oracle instead groups the pooled values by
distinct value: taking c copies of a value that occurs m times contributes C(m, c) relabelings. Convolving over
the distinct values gives the number of relabelings for every (count, sum). Each sum is then judged by comparing
the exact difference in means, as fractions, with the observed one. One division, at the end.
(Small cases are also pinned in tests.py by enumerating every relabeling.)
"""
from collections import Counter
from fractions import Fraction as F
from math import comb


def _sums(a, b):
    na, pooled = len(a), list(a) + list(b)
    ways = {(0, 0): 1}                                  # (values chosen as "a", their sum) -> relabelings
    for v, m in Counter(pooled).items():
        nxt = {}
        for (k, s), w in ways.items():
            for c in range(0, min(m, na - k) + 1):
                key = (k + c, s + c * v)
                nxt[key] = nxt.get(key, 0) + w * comb(m, c)
        ways = nxt
    return {s: w for (k, s), w in ways.items() if k == na}, sum(pooled)


def _diff(s, total, na, nb):
    return F(s, na) - F(total - s, nb)


def perm_p_value(a, b):
    sums, total = _sums(a, b)
    na, nb = len(a), len(b)
    obs = _diff(sum(a), total, na, nb)
    hits = sum(w for s, w in sums.items() if _diff(s, total, na, nb) >= obs)
    return float(F(hits, comb(na + nb, na)))


def perm_p_value_two_sided(a, b):
    sums, total = _sums(a, b)
    na, nb = len(a), len(b)
    obs = abs(_diff(sum(a), total, na, nb))
    hits = sum(w for s, w in sums.items() if abs(_diff(s, total, na, nb)) >= obs)
    return float(F(hits, comb(na + nb, na)))


def check(ref):
    """The relabeling counts add up: P(diff >= d) + P(diff < d) = 1 is implicit; check instead that swapping the
    groups maps the upper tail onto the lower one: p(a, b) + p(b, a) = 1 + P(diff = observed)."""
    a, b = [3, 5, 5, 9, 1], [2, 2, 7, 4]
    sums, total = _sums(a, b)
    obs = _diff(sum(a), total, 5, 4)
    tie = F(sum(w for s, w in sums.items() if _diff(s, total, 5, 4) == obs), comb(9, 5))
    got = ref["perm_p_value"](a, b) + ref["perm_p_value"](b, a)
    return [] if abs(got - float(1 + tie)) < 1e-12 else [f"p(a, b) + p(b, a) = {got}, expected 1 + P(tie) = {float(1 + tie)}"]
