"""Hedging a series.

Series probability. Let P(i, j) be the probability that A takes the series when A still needs i wins and B
still needs j. P(0, j) = 1, P(i, 0) = 0, and conditioning on the next game

    P(i, j) = p * P(i - 1, j) + (1 - p) * P(i, j - 1).

The hedge. Let W(i, j) be the profit the plan must have when A needs i and B needs j. At the end
W(0, j) = +stake and W(i, 0) = -stake. One step earlier a bet of x on A turns W into W + x or W - x, and those
must be the required values after the game:

    W(i, j) + x = W(i - 1, j),    W(i, j) - x = W(i, j - 1)
    =>  W(i, j) = (W(i - 1, j) + W(i, j - 1)) / 2,    x = (W(i - 1, j) - W(i, j - 1)) / 2.

So W(i, j) = stake * (2 Q(i, j) - 1) where Q is the series probability for a fair coin, and the bet is
stake * (Q(i - 1, j) - Q(i, j - 1)). That difference is the chance that the next game is decisive, i.e. that the
other i + j - 2 games (played out regardless) split as exactly i - 1 for A and j - 1 for B:

    x = stake * C(i + j - 2, i - 1) / 2^(i + j - 2).

The real p never appears: the plan works on every path, so no probabilities are needed.

Time O(wins_needed^2) for the probability (O(wins_needed) space) and O(1) big-number operations for the bet.
"""
from math import comb


def series_win_prob(p: float, wins_needed: int) -> float:
    w = wins_needed
    row = [0.0] + [1.0] * w               # row[j] = P(0, j): A needs nothing; row[0] is never read
    for _ in range(w):                    # build P(i, .) from P(i - 1, .)
        new = [0.0] * (w + 1)             # new[0] = P(i, 0) = 0
        for j in range(1, w + 1):
            new[j] = p * row[j] + (1.0 - p) * new[j - 1]
        row = new
    return row[w]


def bet_at(wins_needed: int, stake: float, a_wins: int, b_wins: int) -> float:
    i, j = wins_needed - a_wins, wins_needed - b_wins
    return stake * comb(i + j - 2, i - 1) / 2 ** (i + j - 2)


def first_game_bet(wins_needed: int, stake: float) -> float:
    return bet_at(wins_needed, stake, 0, 0)
