"""Max and min of k dice, and uniform order statistics.

All k dice are <= m with probability (m/s)^k, so P(max = m) = (m/s)^k - ((m-1)/s)^k. Summing tail
probabilities, E[max] = sum_{m=1..s} P(max >= m) = sum_{m=1..s} (1 - ((m-1)/s)^k):

    E[max] = s - sum_{m=1}^{s-1} (m/s)^k

For the minimum, P(min >= m) = ((s - m + 1)/s)^k, so

    E[min] = sum_{j=1}^{s} (j/s)^k        (and E[max] + E[min] = s + 1 by the symmetry m <-> s + 1 - m)

Continuous version: n uniform points cut [0, 1] into n + 1 gaps that are exchangeable, so each gap has
mean 1/(n+1) and the j-th smallest point sits at the end of j gaps:  E[U_(j)] = j / (n + 1).

Time O(sides) for the expectations, O(1) for the rest. Space O(1).
"""


def expected_max(sides: int, k: int) -> float:
    return sides - sum((m / sides) ** k for m in range(1, sides))


def expected_min(sides: int, k: int) -> float:
    return sum((j / sides) ** k for j in range(1, sides + 1))


def expected_order_stat(n: int, j: int) -> float:
    return j / (n + 1)


def prob_max_equals(sides: int, k: int, m: int) -> float:
    return (m / sides) ** k - ((m - 1) / sides) ** k
