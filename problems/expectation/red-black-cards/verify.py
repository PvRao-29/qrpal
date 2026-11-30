"""Independent oracle for red-black-cards, in exact fractions.

- card_game_value: keep the money already won in the problem instead of reducing it away. With r red and b black
  left out of R and B, the money so far is (R - r) - (B - b), and the payoff of the whole game is the money at the
  moment you stop:  W(r, b) = max(money(r, b), E[W(next state)]),  W(0, b) = max(money, ...) at the end.
  The answer is W(R, B) (money 0 at the start). The reference works with the reduced value V = W - money in floats.
- next_card_bet_value: the full optimal-stopping DP, U(r, b) = max(bet now, wait) with bet now = (r - b) / (r + b)
  and the last card forced, instead of the martingale argument that waiting never helps.
"""
from fractions import Fraction as F


def card_game_value(red, black):
    R, B = red, black
    W = {}
    for r in range(0, R + 1):
        for b in range(0, B + 1):
            money = F((R - r) - (B - b))
            if r + b == 0:
                W[(r, b)] = money
                continue
            go = (r * W[(r - 1, b)] if r else 0) + (b * W[(r, b - 1)] if b else 0)
            W[(r, b)] = max(money, F(go) / (r + b))
    return float(W[(R, B)])


def next_card_bet_value(red, black):
    U = {}
    for r in range(0, red + 1):
        for b in range(0, black + 1):
            n = r + b
            if n == 0:
                continue
            now = F(r - b, n)
            if n == 1:
                U[(r, b)] = now
                continue
            wait = ((r * U[(r - 1, b)] if r else 0) + (b * U[(r, b - 1)] if b else 0)) / F(n)
            U[(r, b)] = max(now, wait)
    return float(U[(red, black)])


def covers(t):
    return max(t["args"]) <= 120
