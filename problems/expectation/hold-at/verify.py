"""Independent oracle for hold-at, in exact fractions.

- turn_value_general: push the distribution of the turn total forwards, one roll at a time (the reference recurses
  backwards from the hold): mass that reaches a total >= hold is banked at that total, mass that rolls the bust
  face is lost, the rest rolls again;
- best_hold: no formula. Compute the exact expected score for every hold from 1 to sides^2 (beyond any sensible
  hold) and return the smallest maximiser; ties are exact. Covers dice with up to 12 sides.
"""
from fractions import Fraction as F


def _value(hold, sides, bust):
    live = {0: F(1)}
    banked = F(0)
    while live:
        nxt = {}
        for t, p in live.items():
            if t >= hold:
                banked += p * t
                continue
            share = p / sides
            for j in range(1, sides + 1):
                if j != bust:
                    nxt[t + j] = nxt.get(t + j, F(0)) + share
        live = nxt
    return banked


def turn_value_general(hold, sides, bust):
    return float(_value(hold, sides, bust))


def turn_value(hold):
    return turn_value_general(hold, 6, 1)


def best_hold(sides, bust):
    vals = [(h, _value(h, sides, bust)) for h in range(1, sides * sides + 1)]
    top = max(v for _, v in vals)
    return next(h for h, v in vals if v == top)


def covers(t):
    if t["call"] == "best_hold":
        return t["args"][0] <= 12
    return True
