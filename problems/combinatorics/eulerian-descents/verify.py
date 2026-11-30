"""Independent oracle for descents and excedances.

- n <= 8: every permutation is listed; descents and excedances are counted directly from the definitions.
- Larger n: the explicit alternating formula A(n, k) = sum_{j=0}^{k} (-1)^j C(n + 1, j) (k + 1 - j)^n (inclusion-
  exclusion over "barred" sequences, a different derivation from the insertion recursion), exact integers. The tail
  probability sums it and divides by n! exactly; mean and variance come from the exact distribution for n <= 60.
check(): rows are symmetric, sum to n!, and satisfy Worpitzky's identity x^n = sum_k A(n, k) C(x + k, n).
"""
import itertools
import math
from fractions import Fraction


def _brute(n):
    des, exc = {}, {}
    for p in itertools.permutations(range(n)):
        d = sum(1 for i in range(n - 1) if p[i] > p[i + 1])
        e = sum(1 for i in range(n) if p[i] > i)
        des[d] = des.get(d, 0) + 1
        exc[e] = exc.get(e, 0) + 1
    return des, exc


def _explicit(n, k):
    if n == 0:
        return 1 if k == 0 else 0
    if k < 0 or k > n - 1:
        return 0
    return sum((-1) ** j * math.comb(n + 1, j) * (k + 1 - j) ** n for j in range(k + 1))


def eulerian(n, k):
    if n <= 8:
        return _brute(n)[0].get(k, 0)
    return _explicit(n, k)


def count_excedances(n, k):
    if n <= 8:
        return _brute(n)[1].get(k, 0)
    return _explicit(n, k)


def prob_at_most_descents(n, k):
    if k < 0:
        return 0.0
    return float(Fraction(sum(eulerian(n, j) for j in range(min(k, n - 1) + 1)), math.factorial(n)))


def descent_mean_var(n):
    if n > 60:
        return None
    dist = [eulerian(n, k) for k in range(max(n, 1))]
    N = sum(dist)
    m = Fraction(sum(k * v for k, v in enumerate(dist)), N)
    var = Fraction(sum(k * k * v for k, v in enumerate(dist)), N) - m * m
    return [float(m), float(var)]


def covers(t):
    return t["call"] != "descent_mean_var" or t["args"][0] <= 60


def check(ref):
    fails = []
    for n in (4, 9, 15):
        row = [ref["eulerian"](n, k) for k in range(n)]
        if row != row[::-1] or sum(row) != math.factorial(n):
            fails.append(f"Eulerian row {n} not symmetric or not summing to n!")
        for x in range(0, 6):
            if x ** n != sum(row[k] * math.comb(x + k, n) for k in range(n)):
                fails.append(f"Worpitzky's identity fails for n = {n}, x = {x}")
                break
    return fails
