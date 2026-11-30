"""The two-headed coin.

Bayes in counting form. Weight each coin by (prior count) x (chance it produces the evidence):
a double-headed coin shows `heads` heads in a row with probability 1, a fair one with probability 2^-heads.

    P(double | all heads) = d / (d + (N - d) * 2^-heads)          d = n_double, N = n_coins

Equivalently the odds d : (N - d) get multiplied by 2 for every head seen.

Next flip: a double-headed coin gives heads for sure, a fair one half the time, so with posterior q

    P(next is heads | all heads so far) = q + (1 - q) / 2 = (1 + q) / 2.

Time O(1), space O(1).
"""


def posterior_double_headed(n_coins: int, n_double: int, heads: int) -> float:
    fair_weight = (n_coins - n_double) * 0.5 ** heads
    return n_double / (n_double + fair_weight)


def prob_next_heads(n_coins: int, n_double: int, heads: int) -> float:
    q = posterior_double_headed(n_coins, n_double, heads)
    return q + (1.0 - q) * 0.5
