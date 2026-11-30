"""Leading by a factor: the generalised ballot theorem.

Write the count as a sequence of a+b steps, an A worth +1 and a B worth -k. A stays k-ahead after every ballot iff
every prefix sum is positive. The total is a - kb.

Cycle lemma. For a sequence of +1's and -k's with total s > 0, exactly s of its a+b cyclic rotations have all
partial sums positive. (Repeatedly delete a block of k A's followed by a B: it sums to 0 and contains no good
start, and deleting it changes nothing else; at the end s A's remain, all good.) Rotation classes spread the
C(a+b, a) sequences evenly, so the good ones are a fraction s / (a+b) of all of them:

    P = (a - k b) / (a + b)        when a > k b, else 0,
    count = (a - k b) / (a + b) * C(a + b, a)   (an integer).

Follow-up. Let I_{2j} be the indicator that the counts are level after 2j ballots (j A's and j B's). The first 2j
ballots contain exactly j of each with probability C(2j, j) C(a+b-2j, a-j) / C(a+b, a), so

    E[ties] = sum_{j=1}^{min(a,b)} C(2j, j) C(a+b-2j, a-j) / C(a+b, a).

The terms are positive, so the sum is accurate in floats; consecutive terms have the ratio
    t_{j+1}/t_j = (2j+1)(2j+2)/(j+1)^2 * (a-j)(b-j) / ((n-2j)(n-2j-1)),      n = a + b,
starting from t_0 = 1, which avoids giant binomial coefficients.

Time: O(min(k b, a + b)) big-integer work for the count (one binomial coefficient), O(1) for the probability,
O(min(a, b)) for the follow-up; space O(1).
"""
import math


def count_k_ahead(a, b, k):
    s = a - k * b
    if s <= 0:
        return 0
    return s * math.comb(a + b, a) // (a + b)


def prob_k_ahead(a, b, k):
    s = a - k * b
    if s <= 0:
        return 0.0
    return s / (a + b)


def expected_ties(a, b):
    n = a + b
    t, total = 1.0, 0.0
    for j in range(min(a, b)):
        t *= (2 * j + 1) * (2 * j + 2) / ((j + 1) ** 2) * (a - j) * (b - j) / ((n - 2 * j) * (n - 2 * j - 1))
        total += t
    return total
