"""Independent oracle for world-series, in exact fractions.

- series_win_prob: A wins the series with its w-th win after B has won k < w games, so
  P = sum_k C(w - 1 + k, k) p^w (1 - p)^k (negative binomial), instead of the reference's grid DP;
- bet_at: replication. The position must be worth +stake / -stake at the end, and a fair even-money bet on one game
  changes its value by +x or -x, so its value at every score is the expectation of the terminal payoff under
  50/50 games, V(a, b) = (V(a + 1, b) + V(a, b + 1)) / 2, computed backwards from the finished series. The bet
  before the next game is half the difference between the two values it can move to.
"""
from fractions import Fraction as F
from functools import lru_cache
from math import comb


def series_win_prob(p, wins_needed):
    p, w = F(p), wins_needed
    return float(sum(comb(w - 1 + k, k) * p ** w * (1 - p) ** k for k in range(w)))


def bet_at(wins_needed, stake, a_wins, b_wins):
    w, S = wins_needed, F(stake)

    @lru_cache(maxsize=None)
    def V(a, b):
        if a == w:
            return S
        if b == w:
            return -S
        return (V(a + 1, b) + V(a, b + 1)) / 2

    return float((V(a_wins + 1, b_wins) - V(a_wins, b_wins + 1)) / 2)


def first_game_bet(wins_needed, stake):
    return bet_at(wins_needed, stake, 0, 0)
