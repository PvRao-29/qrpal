"""A turn of Pig under a "hold at h" rule.

Value. Let W(t) be the expected turn score from a turn total of t. If t >= hold you stop: W(t) = t. Otherwise
you roll: the bust face gives 0 and every other face j moves the total to t + j:

    W(t) = (1/s) * sum_{j != bust} W(t + j),        answer W(0).

Fill it in from t = hold + s - 1 down to 0.

Best hold. At a total of t, one more roll changes the expected score by

    (1/s) * sum_{j != bust} (t + j)  -  t  =  (S - t) / s,      S = sum of the faces that do not bust.

Rolling gains while t < S, loses once t > S, and is exactly neutral at t = S. The gain only falls as the total
rises and totals never go down, so comparing with one more roll is the whole decision: roll below S, stop
above. Holding at S and holding at S + 1 differ only in what they do at a total of exactly S, where it makes
no difference, so they tie, and S is the smallest best hold (for sides >= 3 every hold below S stops, with
positive probability, at a total where rolling was strictly better). For an ordinary die with bust face 1,
S = 2 + 3 + 4 + 5 + 6 = 20.

Time O(hold * sides) for the value, O(1) for the best hold; space O(hold + sides).
"""


def turn_value_general(hold: int, sides: int, bust: int) -> float:
    w = [0.0] * (hold + sides)
    for t in range(hold + sides - 1, -1, -1):
        if t >= hold:
            w[t] = float(t)
        else:
            w[t] = sum(w[t + j] for j in range(1, sides + 1) if j != bust) / sides
    return w[0]


def turn_value(hold: int) -> float:
    return turn_value_general(hold, 6, 1)


def best_hold(sides: int, bust: int) -> int:
    return sides * (sides + 1) // 2 - bust
