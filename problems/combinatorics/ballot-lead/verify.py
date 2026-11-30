"""Independent oracle for the k-ahead ballot count, without the cycle lemma.

- count_k_ahead / prob_k_ahead: brute force over the positions of the B ballots for a + b <= 14; otherwise a
  dynamic programme over the lattice of running counts (i A's, j B's), keeping only cells with i > k j, with exact
  integers. The probability divides by math.comb(a + b, a) in exact rationals. Inputs beyond a + b = 4000 (the
  trillion-ballot test) are out of the table's reach and are skipped.
- expected_ties: brute force over all orders for a + b <= 14; otherwise exact rational arithmetic, summing the
  number of orders level after 2j ballots, C(2j, j) C(n - 2j, a - j), over a common denominator C(n, a), up to
  n = 20000; for a dead heat of any size, the identity sum_j C(2j, j) C(2a-2j, a-j) = 4^a in exact integers.
check() compares count and probability, and the k = 1 case with the reflection-principle count
C(a+b-1, a-1) - C(a+b-1, a) (the first ballot must be A; reflect the paths from there that touch the diagonal).
"""
import itertools
import math
from fractions import Fraction


def _brute(a, b, k):
    n, good = a + b, 0
    for pos in itertools.combinations(range(n), b):
        s, A, B, ok = set(pos), 0, 0, True
        for i in range(n):
            if i in s:
                B += 1
            else:
                A += 1
            if A <= k * B:
                ok = False
                break
        good += ok
    return good


def _table(a, b, k):
    # row j: number of good prefixes with i A's and j B's, for i = 0..a
    prev = [0] * (a + 1)
    for i in range(1, a + 1):
        prev[i] = 1                       # all-A prefixes are always ahead
    for j in range(1, b + 1):
        cur = [0] * (a + 1)
        for i in range(1, a + 1):
            if i > k * j:
                cur[i] = cur[i - 1] + prev[i]
        prev = cur
    return prev[a]


def count_k_ahead(a, b, k):
    return _brute(a, b, k) if a + b <= 14 else _table(a, b, k)


def prob_k_ahead(a, b, k):
    return float(Fraction(count_k_ahead(a, b, k), math.comb(a + b, a)))


def expected_ties(a, b):
    n = a + b
    if n <= 14:
        total = 0
        for pos in itertools.combinations(range(n), b):
            s, A, B = set(pos), 0, 0
            for i in range(n):
                if i in s:
                    B += 1
                else:
                    A += 1
                total += A == B
        return total / math.comb(n, a)
    if a == b and n > 20000:
        # a dead heat: sum_{j=0}^{a} C(2j, j) C(2a-2j, a-j) = 4^a, so E[ties] = 4^a / C(2a, a) - 1, exactly
        return float(Fraction(4 ** a, math.comb(2 * a, a)) - 1)
    num = sum(math.comb(2 * j, j) * math.comb(n - 2 * j, a - j) for j in range(1, min(a, b) + 1))
    return float(Fraction(num, math.comb(n, a)))


def covers(t):
    a, b = t["args"][0], t["args"][1]
    if t["call"] == "expected_ties":
        return a + b <= 20000 or a == b
    return a + b <= 4000


def check(ref):
    fails = []
    for a in range(1, 30):
        for b in range(0, 12):
            for k in (1, 2, 3):
                c = ref["count_k_ahead"](a, b, k)
                p = ref["prob_k_ahead"](a, b, k)
                if abs(p - c / math.comb(a + b, a)) > 1e-12:
                    fails.append(f"count and probability disagree at {(a, b, k)}")
            if a > b:
                refl = math.comb(a + b - 1, a - 1) - math.comb(a + b - 1, a)
                if ref["count_k_ahead"](a, b, 1) != refl:
                    fails.append(f"k = 1 count differs from the reflection count at {(a, b)}")
    for n in (1, 2, 5, 40, 300):        # a dead heat: E[ties] = 4^n / C(2n, n) - 1
        want = float(Fraction(4 ** n, math.comb(2 * n, n)) - 1)
        if not math.isclose(ref["expected_ties"](n, n), want, rel_tol=1e-9):
            fails.append(f"expected_ties({n}, {n}) is not 4^n/C(2n, n) - 1")
    return fails
