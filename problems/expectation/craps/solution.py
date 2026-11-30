"""Craps with two n-sided dice.

Counting. Of the n^2 equally likely outcomes, the number with sum k is ways(k) = min(k - 1, 2n + 1 - k)
for 2 <= k <= 2n: it climbs 1, 2, ..., n up to k = n + 1 and then falls back to 1.

Making a point. Once the point is k, only two sums matter: k (win) and n + 1 (lose); everything else is a
re-throw. So the shooter wins with the conditional probability that a decisive throw is the point:

    P(make k) = ways(k) / (ways(k) + ways(n + 1)) = ways(k) / (ways(k) + n).

Whole game. Condition on the first throw:

    P(win) = [ways(n + 1) + ways(2n - 1)] / n^2  +  sum over points k of  (ways(k) / n^2) * P(make k),

where the points are 4 <= k <= 2n - 2 with k != n + 1 (and k != 2n - 1, which only matters for n = 3).
For n = 6: 8/36 + 2 * (3/36 * 3/9 + 4/36 * 4/10 + 5/36 * 5/11) = 244/495.

Time O(n), space O(1).
"""
import math


def _ways(n: int, k: int) -> int:
    return min(k - 1, 2 * n + 1 - k)


def point_win_prob(n: int, point: int) -> float:
    w = _ways(n, point)
    return w / (w + n)


def craps_win_prob(n: int) -> float:
    total = n * n
    terms = [(_ways(n, n + 1) + _ways(n, 2 * n - 1)) / total]
    for k in range(4, 2 * n - 1):
        if k == n + 1 or k == 2 * n - 1:
            continue
        w = _ways(n, k)
        terms.append(w / total * w / (w + n))
    return math.fsum(terms)
