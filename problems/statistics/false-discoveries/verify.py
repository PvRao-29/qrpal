"""Independent oracle for False Discoveries, in exact fractions.

- bonferroni: reject when m p <= alpha, compared exactly;
- benjamini_hochberg: the counting form of the step-up rule: the largest k such that at least k p-values are at
  or below the line k q / m; reject every p-value at or below that line;
- bh_adjusted: straight from its definition, "the smallest q at which BH rejects this hypothesis". BH's rejection
  set only changes at levels q = m p_j / k, so the answer is one of those finitely many candidates; binary-search
  them (rejection is monotone in q), running BH at each probe. No running minimum, unlike the reference.
"""
from fractions import Fraction as F


def bonferroni(pvalues, alpha):
    m = len(pvalues)
    return [i for i, p in enumerate(pvalues) if F(p) * m <= F(alpha)]


def _bh_count(ps, q):
    """How many hypotheses BH rejects at level q (ps exact, sorted)."""
    m = len(ps)
    for k in range(m, 0, -1):
        if ps[k - 1] * m <= k * q:          # p_(k) <= k q / m: the largest passing rank
            return k
    return 0


def benjamini_hochberg(pvalues, q):
    m, q = len(pvalues), F(q)
    for k in range(m, 0, -1):
        line = k * q / m
        if sum(1 for p in pvalues if F(p) <= line) >= k:
            return [i for i, p in enumerate(pvalues) if F(p) <= line]
    return []


def bh_adjusted(pvalues):
    m = len(pvalues)
    if m == 0:
        return []
    ps = sorted(F(p) for p in pvalues)
    cands = sorted({min(F(1), p * m / k) for p in ps for k in range(1, m + 1)} | {F(1)})
    out = []
    for p in pvalues:
        need = sum(1 for x in ps if x <= F(p))        # rejected exactly when BH rejects at least this many
        lo, hi = 0, len(cands) - 1                     # BH at q = 1 rejects everything
        while lo < hi:
            mid = (lo + hi) // 2
            if _bh_count(ps, cands[mid]) >= need:
                hi = mid
            else:
                lo = mid + 1
        out.append(float(cands[lo]))
    return out
