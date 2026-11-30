"""Taking turns: first success wins.

Alternating, A first. Let x = P(A wins) at the start. A succeeds at once with probability p. If A misses (1 - p)
and then B misses (1 - r), the game is exactly back at the start:

    x = p + (1 - p)(1 - r) x    =>    x = p / (1 - (1 - p)(1 - r)) = p / (p + r - p r).

Staggered schedule A, BB, AA, BB, ... Write q = 1 - p and t = 1 - r. Let y = P(A wins) when A is about to start
a block of two attempts. A wins inside the block with probability u = 1 - q^2; otherwise B gets a block of two,
which B wins with probability v = 1 - t^2 and misses entirely with probability t^2, after which we are back at y:

    y = u + (1 - u)(1 - v) y    =>    y = u / (u + v - u v).

From the real start, A has a single attempt, then B a block of two, then A is at y:

    P(A wins) = p + q t^2 y.

The denominators are written as p + r - p r and u + v - u v (not 1 - (1 - p)(1 - r)) so that tiny probabilities
do not lose digits to cancellation. p = 0 is handled separately: A never wins, and with r = 0 as well the
formulas would read 0 / 0.

Time O(1), space O(1).
"""


def first_player_wins(p: float, r: float) -> float:
    if p == 0:
        return 0.0
    return p / (p + r - p * r)


def staggered_race(p: float, r: float) -> float:
    if p == 0:
        return 0.0
    q, t = 1.0 - p, 1.0 - r
    u = p * (2.0 - p)                 # 1 - q^2: A succeeds somewhere in a block of two
    v = r * (2.0 - r)                 # 1 - t^2: B succeeds somewhere in a block of two
    y = u / (u + v - u * v)
    return p + q * t * t * y
