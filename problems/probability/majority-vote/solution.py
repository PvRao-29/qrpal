"""Majority vote with unequal voters (the Poisson-binomial distribution).

Let dist[j] = P(exactly j of the voters processed so far are correct). Adding a voter who is correct with
probability p either keeps the count or raises it by one:

    new[j] = dist[j] * (1 - p) + dist[j - 1] * p

Start from dist = [1] (zero voters, zero correct). After all n voters,

    P(exactly k correct)  = dist[k]
    P(majority correct)   = sum of dist[j] for j > n / 2, i.e. j >= n // 2 + 1   (a tie is not a majority)

Only sums and products of non-negative numbers are involved, so there is no cancellation.

Time O(n^2), space O(n).
"""
from typing import List


def count_distribution(ps: List[float]) -> List[float]:
    dist = [1.0]
    for p in ps:
        q = 1.0 - p
        stay = [v * q for v in dist] + [0.0]        # this voter is wrong
        move = [0.0] + [v * p for v in dist]        # this voter is right
        dist = [a + b for a, b in zip(stay, move)]
    return dist


def prob_majority_correct(ps: List[float]) -> float:
    dist = count_distribution(ps)
    return sum(dist[len(ps) // 2 + 1:])


def prob_exactly(ps: List[float], k: int) -> float:
    if k < 0 or k > len(ps):
        return 0.0
    return count_distribution(ps)[k]
