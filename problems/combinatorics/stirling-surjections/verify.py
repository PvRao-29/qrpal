"""Independent oracle for Stirling numbers, surjections and Bell numbers.

- Brute force for small n: every function {1..n} -> {1..k} (itertools.product) for surjections; S2 and Bell
  numbers by generating restricted growth strings (the block of element i is at most one more than the largest
  block used so far); S1 by walking the cycles of every permutation.
- Larger n: S2 and surjections by inclusion-exclusion over the empty boxes,
  surj(n, k) = sum_j (-1)^j C(k, j) (k - j)^n, S2 = surj / k!; Bell numbers by the Bell triangle (each row starts
  with the last entry of the previous one, and each entry adds the one above-left); S1 for n <= 100 by inverting
  the lower-triangular matrix of S2 numbers (the signed first-kind matrix is its inverse), beyond that skipped.
- expected_blocks: sum_k k S2(n, k) / B(n) in exact rationals, from the inclusion-exclusion S2.
"""
import itertools
import math
from fractions import Fraction


def _rgs_counts(n):
    out = {}

    def rec(i, mx):
        if i == n:
            out[mx] = out.get(mx, 0) + 1
            return
        for b in range(mx + 1):
            rec(i + 1, max(mx, b + 1))
    rec(0, 0)
    return out                                   # number of blocks -> count


def _surj_ie(n, k):
    if k < 0:
        return 0
    return sum((-1) ** j * math.comb(k, j) * (k - j) ** n for j in range(k + 1))


def stirling2(n, k):
    if n <= 8:
        return _rgs_counts(n).get(k, 0)
    if k < 0 or k > n:
        return 0
    return _surj_ie(n, k) // math.factorial(k)


def surjections(n, k):
    if n <= 6 and 0 <= k <= 6:
        return sum(1 for f in itertools.product(range(k), repeat=n) if len(set(f)) == k)
    if k < 0 or k > n:
        return 0
    return _surj_ie(n, k)


def bell(n):
    if n <= 8:
        return sum(_rgs_counts(n).values())
    row = [1]
    for _ in range(n - 1):
        new = [row[-1]]
        for v in row:
            new.append(new[-1] + v)
        row = new
    return row[-1]


_S1_CACHE = {}


def _s1_table(N):
    if N in _S1_CACHE:
        return _S1_CACHE[N]
    S = [[stirling2(i, j) if i > 8 else _rgs_counts(i).get(j, 0) for j in range(N + 1)] for i in range(N + 1)]
    inv = [[Fraction(0)] * (N + 1) for _ in range(N + 1)]
    for i in range(N + 1):                       # forward substitution, S lower triangular with unit diagonal
        inv[i][i] = Fraction(1)
        for j in range(i - 1, -1, -1):
            inv[i][j] = -sum(S[i][m] * inv[m][j] for m in range(j, i))
    _S1_CACHE[N] = inv
    return inv


def stirling1(n, k):
    if n <= 8:
        if k < 0 or k > n:
            return 0
        cnt = 0
        for p in itertools.permutations(range(n)):
            seen, c = [False] * n, 0
            for i in range(n):
                if not seen[i]:
                    c += 1
                    j = i
                    while not seen[j]:
                        seen[j] = True
                        j = p[j]
            cnt += c == k
        return cnt
    if k < 0 or k > n:
        return 0
    inv = _s1_table(n)
    return abs(int(inv[n][k]))


def expected_blocks(n):
    if n == 0:
        return 0.0
    num = sum(k * stirling2(n, k) for k in range(n + 1))
    return float(Fraction(num, bell(n)))


def covers(t):
    return t["call"] != "stirling1" or t["args"][0] <= 100
