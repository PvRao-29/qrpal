"""Running total of die rolls.

Rolls to reach n. Let E(m) be the expected number of rolls still needed when the total is m short of the
target; E(m) = 0 for m <= 0. One roll is always made, and a roll of j leaves m - j to go:

    E(m) = 1 + (1/s) * sum_{j=1..s} E(m - j).

For m <= s + 1 this gives E(m) = (1 + 1/s)^(m - 1); for large m, E(m) ~ (m + (s - 1)/3) / ((s + 1)/2).

Hitting x exactly. Let h(m) be the probability that the total ever equals m; h(0) = 1 (it starts there) and
h(m) = 0 for m < 0. The total reaches m by first being at m - j and then rolling j, for exactly one j:

    h(m) = (1/s) * sum_{j=1..s} h(m - j).

h(m) -> 1 / E[roll] = 2 / (s + 1): over a long stretch the total lands on one number in every E[roll].

Both are O(n * s) time with a plain window sum (kept that way rather than a running window, which would
accumulate rounding error) and O(n) space.
"""


def expected_rolls_to_reach(n: int, sides: int) -> float:
    s = sides
    e = [0.0] * (n + 1)                           # e[m] for m = 0..n; e[0] = 0
    for m in range(1, n + 1):
        e[m] = 1.0 + sum(e[max(0, m - s):m]) / s  # terms with m - j <= 0 are zero
    return e[n]


def prob_sum_hits(x: int, sides: int) -> float:
    s = sides
    h = [0.0] * (x + 1)
    h[0] = 1.0
    for m in range(1, x + 1):
        h[m] = sum(h[max(0, m - s):m]) / s
    return h[x]
