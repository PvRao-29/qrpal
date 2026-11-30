"""Stop before you bust.

Value. Let V(t) be the value of holding total t with the option to keep rolling; V(t) = 0 for t > limit.

    V(t) = max( t,  (1/s) * sum_{j=1..s} V(t + j) ),      answer V(0).

Fill it in for t = limit, limit - 1, ..., 0.

Threshold. Compare stopping at t with rolling exactly once more and then stopping. With m = min(s, limit - t)
safe faces, one more roll is worth (m t + m (m + 1) / 2) / s, so rolling once more does not beat stopping iff

    m (m + 1) / 2  <=  (s - m) t.

As t goes up, m goes down and the right side goes up, so once the inequality holds it holds at every larger
total. The totals where it holds are therefore never left once entered, which makes "look one roll ahead" the
optimal rule: the threshold is the smallest t satisfying the inequality (ties stop). The test is in integers,
so ties are decided exactly.

Time O(limit * sides) for the value and O(limit) for the threshold; space O(limit).
"""


def bust_game_value(limit: int, sides: int) -> float:
    s = sides
    v = [0.0] * (limit + s + 1)                  # v[t] = 0 for t > limit
    for t in range(limit, -1, -1):
        roll = sum(v[t + 1:t + s + 1]) / s
        v[t] = max(float(t), roll)
    return v[0]


def stick_threshold(limit: int, sides: int) -> int:
    s = sides
    for t in range(limit + 1):
        m = min(s, limit - t)                    # faces that do not bust from t
        if m * (m + 1) <= 2 * (s - m) * t:
            return t
    return limit
