"""Matches: letters in random envelopes.

Derangements. Letter 1 goes to some envelope j != 1 (n - 1 choices). Either letter j goes to envelope 1 (a swap,
leaving a derangement of the other n - 2), or it does not (then "letter j must avoid envelope 1" is a derangement
of n - 1 items). So

    D(n) = (n - 1) (D(n-1) + D(n-2)),   D(0) = 1, D(1) = 0.

Inclusion-exclusion gives the same numbers in closed form: D(n) = n! * sum_{j=0..n} (-1)^j / j!.

P(no match) = D(n) / n!  ->  1/e.
P(exactly k matches) = C(n, k) D(n-k) / n!: choose which k letters are right, derange the rest.

Mean and variance by indicators. I_i = 1 if letter i is right: E[I_i] = 1/n, so E[matches] = 1 for every n.
E[I_i I_j] = 1 / (n (n - 1)) for i != j, so E[M (M - 1)] = n (n - 1) * 1 / (n (n - 1)) = 1 when n >= 2, and
Var = E[M(M-1)] + E[M] - E[M]^2 = 1. For n = 1 the single letter always matches: variance 0.

Time O(n) big-integer steps, space O(1).
"""
import math


def derangements(n: int) -> int:
    prev, cur = 1, 0                     # D(0), D(1)
    if n == 0:
        return prev
    for i in range(2, n + 1):
        prev, cur = cur, (i - 1) * (prev + cur)
    return cur


def prob_no_match(n: int) -> float:
    return derangements(n) / math.factorial(n)


def prob_exactly_k_matches(n: int, k: int) -> float:
    if k < 0 or k > n:
        return 0.0
    return math.comb(n, k) * derangements(n - k) / math.factorial(n)


def expected_matches(n: int) -> float:
    return 1.0


def variance_matches(n: int) -> float:
    return 1.0 if n >= 2 else 0.0
