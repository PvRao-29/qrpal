"""Pattern avoidance: Catalan for every pattern of length 3, Simion-Schmidt for pairs, RSK for 1234.

One pattern of length 3. Reverse, complement and inverse map avoiders of one pattern to avoiders of its image, so
there are two classes: {132, 231, 213, 312} and {123, 321}. For 132: in an avoider of 132, every entry to the left of
n is larger than every entry to its right (else a small-left, n, middle-right makes 132), so splitting at n gives
C_n = sum_k C_k C_{n-1-k}. For 123: the left-to-right minima and the remaining entries must form two decreasing
sequences; the standard bijection (Simion-Schmidt / Knuth) matches them to 132-avoiders. Either way: Catalan.

Two patterns (follow-up of the set). By the same symmetries the 15 pairs fall into three classes:
  {123, 321}: Erdos-Szekeres, every sequence of length >= 5 has a monotone subsequence of length 3, so 0 for n >= 5
              (1, 1, 2, 4, 4 for n = 0..4);
  {123, 231}, {123, 312}, {321, 132}, {321, 213}: C(n, 2) + 1;
  all other pairs: 2^{n-1} (n >= 1), 1 for n = 0.

1234. A permutation avoids 1234 iff its longest increasing subsequence has length <= 3. Robinson-Schensted maps
permutations bijectively to pairs of standard tableaux of the same shape, and the first-row length is the LIS
(Schensted). So the count is sum over shapes lambda of n with lambda_1 <= 3 of (f^lambda)^2, each f^lambda from the
hook length formula. Shapes with first row <= 3 have conjugates with at most 3 rows: (3^a 2^b 1^c), O(n^2) of them.

Time O(1) binomials for length 3, O(n^3) big-integer operations for 1234; space O(n).
"""
import math

_ROT = {(1, 2, 3): {(2, 3, 1), (3, 1, 2)}, (3, 2, 1): {(1, 3, 2), (2, 1, 3)}}


def avoiders3(n, pattern):
    return math.comb(2 * n, n) // (n + 1)


def avoid_two3(n, p, q):
    p, q = tuple(p), tuple(q)
    if {p, q} == {(1, 2, 3), (3, 2, 1)}:
        return [1, 1, 2, 4, 4][n] if n <= 4 else 0
    for mono, partners in _ROT.items():
        if (p == mono and q in partners) or (q == mono and p in partners):
            return math.comb(n, 2) + 1
    return 1 if n == 0 else 2 ** (n - 1)


def _hooks(rows):
    n = sum(rows)
    if n == 0:
        return 1
    cols = [sum(1 for r in rows if r > j) for j in range(rows[0])]
    prod = 1
    for i, r in enumerate(rows):
        for j in range(r):
            prod *= (r - j) + (cols[j] - i) - 1
    return math.factorial(n) // prod


def avoiders_1234(n):
    total = 0
    for a in range(n // 3 + 1):
        for b in range((n - 3 * a) // 2 + 1):
            c = n - 3 * a - 2 * b
            rows = [3] * a + [2] * b + [1] * c
            f = _hooks(rows)
            total += f * f
    return total
