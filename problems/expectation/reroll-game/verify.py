"""Independent oracle for reroll-game.

- game_value: backward induction written literally, V_1 = mean face, V_k = (1/s) sum_faces max(face, V_{k-1}), in
  exact fractions (the reference finds the cut-off face with int() and sums ranges);
- value_with_fee: the Bellman equation V = (1/s) sum_faces max(face, V - cost) (re-rolling is worth V minus the
  fee), solved for its fixed point by bisection in 60-digit decimals. g(V) = RHS - V is strictly decreasing, so
  the root is unique; no scan over threshold policies.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def game_value(sides, rolls):
    v = F(sides + 1, 2)
    for _ in range(rolls - 1):
        v = sum(max(F(f), v) for f in range(1, sides + 1)) / sides
    return float(v)


def value_with_fee(sides, cost):
    with localcontext() as c:
        c.prec = 60
        cst, s = D(repr(cost)), sides
        g = lambda V: sum(max(D(f), V - cst) for f in range(1, s + 1)) / s - V
        lo, hi = D(1), D(s)                      # g(1) >= 0 (RHS >= mean >= 1), g(s) <= 0 (RHS <= s)
        for _ in range(220):
            mid = (lo + hi) / 2
            if g(mid) > 0:
                lo = mid
            else:
                hi = mid
        return float((lo + hi) / 2)
