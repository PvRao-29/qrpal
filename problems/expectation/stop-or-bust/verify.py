"""Independent oracle for stop-or-bust: the full backward induction, with the answers read off its decisions
(the reference uses the one-step-lookahead criterion for the threshold).

- value: v(t) = max(t, mean of v(t + j) over faces j, with v = 0 above the limit), from the limit down, in
  60-digit decimals;
- threshold: ties must be decided exactly, so scan down from the limit in exact fractions while stopping is optimal
  (there v(t) = t, so the fractions stay small); the threshold is one above the first total where rolling is
  strictly better. Then confirm with the decimal DP that rolling stays strictly better at every lower total, so
  the optimal rule really is of threshold form.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _dp(limit, s):
    v = [D(0)] * (limit + s + 2)
    roll = [D(0)] * (limit + 1)
    for t in range(limit, -1, -1):
        roll[t] = sum(v[t + 1:t + s + 1]) / s
        v[t] = max(D(t), roll[t])
    return v, roll


def bust_game_value(limit, sides):
    with localcontext() as c:
        c.prec = 60
        return float(_dp(limit, sides)[0][0])


def stick_threshold(limit, sides):
    s = sides
    v = {t: F(0) for t in range(limit + 1, limit + s + 1)}
    k = 0
    for t in range(limit, -1, -1):
        roll = sum(v[t + j] for j in range(1, s + 1)) / s
        if F(t) >= roll:
            v[t] = F(t)
        else:
            k = t + 1
            break
    with localcontext() as c:
        c.prec = 60
        _, roll = _dp(limit, s)
        assert all(roll[t] > t for t in range(k)), "the optimal rule is not a threshold rule"
    return k
