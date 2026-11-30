"""Independent oracle for pattern avoidance.

- n <= 8: every permutation is listed and checked against the patterns (all index triples / quadruples).
- One pattern of length 3, larger n: the first-return style recursion for 132-avoiders (split at the position of n:
  everything left of n exceeds everything right of it), computed as the convolution c_n = sum c_k c_{n-1-k} for
  n <= 600 (the reference never uses it); beyond that, the reflection count C(2n, n) - C(2n, n + 1).
- Pairs: every avoider is generated, for n <= 12, by inserting the largest value into the avoiders of n - 1 and
  checking only the triples through the new value. The two tests at n = 2000 are beyond it and skipped.
- 1234, n <= 25: a dynamic programme over partial permutations, state = number of patience-sorting tails (at most 3)
  and how many unused values fall in each gap between the tails. Larger n: Gessel's closed form
  2 sum_k C(2k, k) C(n, k)^2 (3k^2 + 2k + 1 - n - 2nk) / ((k + 1)^2 (k + 2) (n - k + 1)), in exact rationals.
"""
import itertools
import math
from fractions import Fraction
from functools import lru_cache


def _contains(p, pat):
    k = len(pat)
    target = tuple(pat)
    for idx in itertools.combinations(range(len(p)), k):
        vals = [p[i] for i in idx]
        ranks = tuple(sorted(vals).index(v) + 1 for v in vals)
        if ranks == target:
            return True
    return False


def avoiders3(n, pattern):
    if n <= 8:
        return sum(1 for p in itertools.permutations(range(1, n + 1)) if not _contains(p, pattern))
    if n <= 600:
        c = [1]
        for m in range(n):
            c.append(sum(c[k] * c[m - k] for k in range(m + 1)))
        return c[n]
    return math.comb(2 * n, n) - math.comb(2 * n, n + 1)


def _grow(n, pats):
    """All permutations of 1..n avoiding every pattern in pats (length 3), built by inserting the largest value into
    the avoiders of n - 1 (deleting n from an avoider leaves an avoider). A new occurrence must use the new value, so
    only the triples through it are checked."""
    level = [()]
    for m in range(1, n + 1):
        nxt = []
        for perm in level:
            for pos in range(m):
                q = perm[:pos] + (m,) + perm[pos:]
                bad = False
                for i in range(m):
                    if i == pos:
                        continue
                    for j in range(i + 1, m):
                        if j == pos:
                            continue
                        idx = sorted((i, j, pos))
                        vals = [q[x] for x in idx]
                        ranks = tuple(sorted(vals).index(v) + 1 for v in vals)
                        if ranks in pats:
                            bad = True
                            break
                    if bad:
                        break
                if not bad:
                    nxt.append(q)
        level = nxt
    return len(level)


def avoid_two3(n, p, q):
    if n <= 12:
        return _grow(n, {tuple(p), tuple(q)})
    return None


def _lis_dp(n):
    @lru_cache(maxsize=None)
    def go(gaps):
        # gaps: counts of unused values in the intervals below t1, (t1,t2), ..., above the top tail
        m = len(gaps) - 1                     # number of tails defined
        if sum(gaps) == 0:
            return 1
        total = 0
        for j, cnt in enumerate(gaps):
            for i in range(cnt):              # choose the (i+1)-th smallest unused value in interval j
                below, above = i, cnt - 1 - i
                g = list(gaps)
                if j < m:                     # it replaces tail j+1: values above it in this interval join the next
                    g[j] = below
                    g[j + 1] += above
                else:                         # it extends the longest increasing subsequence
                    if m == 3:
                        continue
                    g[j] = below
                    g.append(above)
                    if m + 1 == 3 and above:
                        continue              # values above a length-3 tail could never be placed
                total += go(tuple(g))
        return total
    return go((n,))


def _gessel(n):
    s = Fraction(0)
    for k in range(n + 1):
        s += Fraction(math.comb(2 * k, k) * math.comb(n, k) ** 2 * (3 * k * k + 2 * k + 1 - n - 2 * n * k),
                      (k + 1) ** 2 * (k + 2) * (n - k + 1))
    return int(2 * s)


def covers(t):
    return t["call"] != "avoid_two3" or t["args"][0] <= 12


def avoiders_1234(n):
    if n <= 8:
        return sum(1 for p in itertools.permutations(range(1, n + 1)) if not _contains(p, [1, 2, 3, 4]))
    if n <= 25:
        return _lis_dp(n)
    return _gessel(n)
