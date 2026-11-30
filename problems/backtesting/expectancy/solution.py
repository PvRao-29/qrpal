"""Expectancy, break-even hit rate, and the Sharpe ratio of a stream of independent bets.

One bet X is +W with probability p and -L with probability q = 1 - p.

    E[X]   = p W - q L                         (expectancy)
    E[X]   = 0  <=>  p = L / (W + L)           (break-even hit rate)
    Var[X] = p q (W + L)^2                     (two points a distance W + L apart)

    Sharpe per bet = (p W - q L) / ((W + L) sqrt(p q)) = (p - p_breakeven) / sqrt(p q)

N independent bets: the mean is N E[X] and the variance N Var[X], so the Sharpe ratio is sqrt(N) times the
per-bet figure.

Time O(1), space O(1).
"""
import math


def expectancy(p, avg_win, avg_loss):
    return p * avg_win - (1.0 - p) * avg_loss


def breakeven_hit_rate(avg_win, avg_loss):
    return avg_loss / (avg_win + avg_loss)


def sharpe_per_bet(p, avg_win, avg_loss):
    if p <= 0 or p >= 1 or avg_win + avg_loss == 0:
        return None
    sd = (avg_win + avg_loss) * math.sqrt(p * (1.0 - p))
    return expectancy(p, avg_win, avg_loss) / sd


def annual_sharpe_from_bets(p, avg_win, avg_loss, bets_per_year):
    s = sharpe_per_bet(p, avg_win, avg_loss)
    if s is None:
        return None
    return s * math.sqrt(bets_per_year)
