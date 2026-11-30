"""Independent oracle for indicators: brute force, no indicators and no linearity.

- expected_loops: follow every possible sequence of tie choices for n <= 5 noodles (113400 paths at n = 5),
  tracking which ends belong to which strand with union-find, each path weighted exactly by the product of
  1 / (number of pairs available) at every tie;
- expected_mixed_adjacent: enumerate every distinct arrangement of b boys and g girls (all equally likely) for
  b + g <= 14 and average the number of mixed neighbouring pairs.
For larger inputs, two exact computations that still avoid indicators:
- loops: a Markov chain on the number of strands k. Of the C(2k, 2) equally likely pairs of loose ends exactly k
  are the two ends of one strand, so a tie closes a loop with probability k / C(2k, 2); the expected number of
  loops accumulates that probability step by step (50-digit decimals). The brute force checks this step count.
- line: a DP over positions that counts, over all C(b + g, g) arrangements, the number of arrangements and the
  total number of mixed neighbouring pairs, by (boys placed, girls placed, type of the last one); exact integers.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from itertools import combinations
from math import comb


def _loops(ends, strand_of, loops):
    if not ends:
        return F(loops)
    pairs = list(combinations(ends, 2))
    total = F(0)
    for a, b in pairs:
        rest = [e for e in ends if e not in (a, b)]
        sa, sb = strand_of[a], strand_of[b]
        if sa == sb:
            total += _loops(rest, strand_of, loops + 1)
        else:
            merged = {e: (sa if s == sb else s) for e, s in strand_of.items()}
            total += _loops(rest, merged, loops)
    return total / len(pairs)


def expected_loops(n):
    if n <= 5:
        ends = list(range(2 * n))
        return float(_loops(ends, {e: e // 2 for e in ends}, 0))
    with localcontext() as c:
        c.prec = 50
        return float(sum(D(k) / D(comb(2 * k, 2)) for k in range(1, n + 1)))


def _line_dp(b, g):
    """(number of arrangements, total mixed pairs over all of them), by DP over (boys, girls, last type)."""
    cnt = {(1, 0, 0): 1, (0, 1, 1): 1}
    mix = {(1, 0, 0): 0, (0, 1, 1): 0}
    for total_placed in range(1, b + g):
        ncnt, nmix = {}, {}
        for (i, j, last), c in cnt.items():
            m = mix[(i, j, last)]
            for typ, ni, nj in ((0, i + 1, j), (1, i, j + 1)):
                if ni > b or nj > g:
                    continue
                key = (ni, nj, typ)
                ncnt[key] = ncnt.get(key, 0) + c
                nmix[key] = nmix.get(key, 0) + m + (c if typ != last else 0)
        cnt, mix = ncnt, nmix
    keys = [k for k in cnt if k[0] == b and k[1] == g]
    return sum(cnt[k] for k in keys), sum(mix[k] for k in keys)


def expected_mixed_adjacent(b, g):
    n = b + g
    if n < 2:
        return 0.0
    if n > 14:
        arrangements, mixed = _line_dp(b, g)
        return float(F(mixed, arrangements))
    total = 0
    for girls in combinations(range(n), g):
        s = set(girls)
        total += sum(1 for i in range(n - 1) if (i in s) != (i + 1 in s))
    return float(F(total, comb(n, g)))


def covers(t):
    if t["call"] == "expected_mixed_adjacent":
        return max(t["args"]) <= 1000
    return True
