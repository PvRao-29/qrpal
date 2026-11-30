"""Rubinstein alternating-offers bargaining.

Let s_t be the share the proposer of round t keeps. The responder accepts the smallest offer worth at least what
they get by rejecting, which is their own proposer share next round, discounted: s_t = 1 - d_resp s_(t+1).

Infinite horizon: stationarity gives x = 1 - d2 y (player 1 proposing) and y = 1 - d1 x (player 2 proposing), so
    x = (1 - d2) / (1 - d1 d2),   player 2 gets d2 (1 - d1) / (1 - d1 d2).
Computed as (1 - d2) / ((1 - d1) + d1 (1 - d2)) to keep accuracy when both factors are near 1.

Finite horizon T: s_T = 1, and two steps give s_t = (1 - d2) + D s_(t+2), D = d1 d2. With m = floor(T / 2),
    T = 2m + 1:  s_1 = (1 - d2)(1 + D + ... + D^(m-1)) + D^m
    T = 2m:      s_1 = (1 - d2)(1 + D + ... + D^(m-1)).
The geometric sum is (1 - D^m) / (1 - D), or m when D = 1.

Time O(log T) (a power), space O(1).
"""


def rubinstein(d1, d2):
    x = (1 - d2) / ((1 - d1) + d1 * (1 - d2))
    return [x, 1 - x]


def finite_bargaining(d1, d2, rounds):
    D = d1 * d2
    m = rounds // 2
    geo = m if D == 1 else (1 - D ** m) / (1 - D)
    x = (1 - d2) * geo + (D ** m if rounds % 2 else 0.0)
    return [x, 1 - x]
