"""m people on the same birthday.

Count the assignments of n labelled people to d days in which every day gets fewer than m people. Choosing
how many people k_i each day gets, the number of assignments is n! / (k_1! ... k_d!), so the count is

    c_n = n! * [x^n] E(x)^d,        E(x) = 1 + x + x^2/2! + ... + x^(m-1)/(m-1)!,

and P(some day has at least m people) = 1 - c_n / d^n.

Expanding E(x)^d one day at a time is a DP with O(d n m) steps:  c_day[i] = sum_j C(i, j) c_prev[i - j].
There is a shortcut. Q = E^d satisfies E Q' = d E' Q. Comparing coefficients, and writing the result for the
counts c_k themselves, gives a recurrence in the number of people:

    k * c_k = sum_{j=1..m-1} C(k, j) * ((d + 1) j - k) * c_{k-j},        c_0 = 1.

For m = 2 this is c_k = (d - k + 1) c_{k-1}, the ordinary birthday product. The c_k are integers, so Python's
big integers keep everything exact; the only rounding is the final division. That matters twice: the terms
change sign once k > d + 1, and 1 - c_n / d^n is a subtraction of nearly equal numbers when the answer is small.

min_people_multi walks k upwards with the same recurrence until the probability reaches q. Certainty is the
pigeonhole principle: d (m - 1) + 1 people.

Time O(n m) big-integer operations for one probability and O(answer * m) for the search; space O(m).
"""
from fractions import Fraction
from math import comb


def _counts(d: int, m: int):
    """Yields c_0, c_1, c_2, ...: the number of ways to give k people birthdays with no day used m times."""
    recent = [1]                                   # c_{k-1}, c_{k-2}, ... (at most m - 1 of them)
    yield 1
    k = 0
    while True:
        k += 1
        total = 0
        for j in range(1, min(k, m - 1) + 1):
            total += comb(k, j) * ((d + 1) * j - k) * recent[j - 1]
        c = total // k                             # exact: the sum is always a multiple of k
        yield c
        recent = [c] + recent[:m - 2]


def prob_multi_birthday(n: int, d: int, m: int) -> float:
    if n < m:
        return 0.0
    if n > d * (m - 1):
        return 1.0                                 # pigeonhole
    for k, c in enumerate(_counts(d, m)):
        if k == n:
            total = d ** n
            return float(Fraction(total - c, total))


def min_people_multi(d: int, m: int, q: float) -> int:
    if q >= 1.0:
        return d * (m - 1) + 1                     # pigeonhole
    target = Fraction(q)                           # the exact value of the float q
    total = 1
    for k, c in enumerate(_counts(d, m)):
        if k > 0:
            total *= d
        if Fraction(total - c, total) >= target:
            return k
