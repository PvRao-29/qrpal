"""Counting outcomes, the complement rule and the union rule.

Two fair dice with s sides have s^2 equally likely ordered outcomes (a, b). The number with a + b = t is the
number of a in 1..s for which b = t - a is also in 1..s:

    P(sum = t) = (s - |t - (s + 1)|) / s^2      for 2 <= t <= 2s,   0 otherwise.

At least one success in n independent trials: go through the complement, P(none) = (1 - p)^n.

Union (inclusion-exclusion): add the singles, subtract what was counted twice, add back what was removed
once too often:

    P(A or B)      = P(A) + P(B) - P(A and B)
    P(A or B or C) = sum of singles - sum of pairs + triple.

Bounds on P(neither) = 1 - P(A or B) when only P(A) and P(B) are known: the overlap P(A and B) can be
anything between max(0, pa + pb - 1) and min(pa, pb), so

    max(0, 1 - pa - pb)  <=  P(neither)  <=  1 - max(pa, pb).

Time O(1), space O(1).
"""


import math


def prob_sum(sides: int, total: int) -> float:
    ways = sides - abs(total - (sides + 1))
    return max(0, ways) / (sides * sides)


def prob_at_least_one(p: float, n: int) -> float:
    # 1 - (1 - p)^n written so that a tiny p keeps its digits: 1 - (1 - 1e-12)^3 in floats keeps only about 4.
    if n == 0:
        return 0.0
    if p >= 1.0:
        return 1.0
    return -math.expm1(n * math.log1p(-p))


def prob_union(pa: float, pb: float, pab: float) -> float:
    return pa + pb - pab


def prob_union3(singles: list, pairs: list, triple: float) -> float:
    return sum(singles) - sum(pairs) + triple


def prob_neither_bounds(pa: float, pb: float) -> list:
    lowest = max(0.0, 1.0 - pa - pb)       # as little overlap as possible: the events cover as much as they can
    highest = 1.0 - max(pa, pb)            # one event inside the other: together they cover only the bigger one
    return [lowest, highest]
