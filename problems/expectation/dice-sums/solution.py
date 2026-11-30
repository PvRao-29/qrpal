"""Sums of dice.

Distribution. Add the dice one at a time. If d[i] is the probability that the first k dice total k + i, then the
total of k + 1 dice is reached from every total one face lower:

    new[i + j] += d[i] / s        for each face offset j = 0 .. s - 1

(a convolution of d with the uniform distribution of one die). Start from d = [1] for zero dice. The result has
n (s - 1) + 1 entries, for totals n .. n s.

Mean and variance. One die has mean (s + 1) / 2 and variance E[X^2] - E[X]^2 = (s + 1)(2s + 1)/6 - (s + 1)^2/4
= (s^2 - 1) / 12. Means always add; variances add because the dice are independent:

    mean = n (s + 1) / 2,     variance = n (s^2 - 1) / 12.

Tail. P(total >= t) is the sum of the entries from index t - n on (summed directly, so that small tails keep
their relative accuracy).

Time O(n^2 s^2) for the distribution, O(1) for the mean and variance; space O(n s).
"""
import math


def sum_distribution(n: int, sides: int) -> list:
    dist = [1.0]
    for _ in range(n):
        new = [0.0] * (len(dist) + sides - 1)
        for i, p in enumerate(dist):
            share = p / sides
            for j in range(sides):
                new[i + j] += share
        dist = new
    return dist


def sum_mean_variance(n: int, sides: int) -> list:
    return [n * (sides + 1) / 2, n * (sides * sides - 1) / 12]


def prob_sum_at_least(n: int, sides: int, t: int) -> float:
    if t <= n:
        return 1.0
    if t > n * sides:
        return 0.0
    return math.fsum(sum_distribution(n, sides)[t - n:])
