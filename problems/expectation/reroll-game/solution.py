"""Roll again? Optimal stopping on a die.

Finite horizon. Let f(k) be the value with k rolls left. f(1) = (s + 1) / 2. With k rolls left you see a face x
and compare it with what re-rolling is worth, f(k - 1):

    f(k) = (1/s) * sum_{x=1..s} max(x, f(k - 1)).

With m = floor(f(k - 1)) the faces 1..m are re-rolled and m+1..s are kept, so each step is O(1):

    f(k) = (m * f(k - 1) + (m + 1 + ... + s)) / s.

Fee per re-roll, no horizon. Let V be the value before a (free) roll. After seeing x you either keep x or pay c
and are back in the same position, worth V - c:

    V = (1/s) * sum_{x=1..s} max(x, V - c).

The optimal rule is a threshold "keep x >= k". For a fixed k the value W_k solves
W_k = (k + ... + s)/s + ((k - 1)/s)(W_k - c), i.e.

    W_k = ((k + ... + s) - c (k - 1)) / (s - k + 1),

and V = max_k W_k (every W_k is the value of a legal strategy, and the optimal strategy is one of them).

Time O(rolls) and O(sides); space O(1).
"""


def game_value(sides: int, rolls: int) -> float:
    s = sides
    f = (s + 1) / 2.0
    for _ in range(rolls - 1):
        m = min(int(f), s)                                  # faces 1..m are worth less than re-rolling
        f = (m * f + (s * (s + 1) - m * (m + 1)) / 2.0) / s
    return f


def value_with_fee(sides: int, cost: float) -> float:
    s = sides
    best = (s + 1) / 2.0                                    # k = 1: keep everything, never re-roll
    for k in range(2, s + 1):
        kept = (s * (s + 1) - (k - 1) * k) / 2.0            # k + (k+1) + ... + s
        best = max(best, (kept - cost * (k - 1)) / (s - k + 1))
    return best
