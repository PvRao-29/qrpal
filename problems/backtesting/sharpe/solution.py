"""Sharpe ratio, information ratio, and the years of data needed to trust a Sharpe ratio.

Per-period Sharpe = mean / sample sd. Under i.i.d. returns a year's mean is P times the period mean and a year's
sd is sqrt(P) times the period sd, so the annualised ratio is (mean / sd) * sqrt(P).

The t-statistic of the mean from n returns is mean / (sd / sqrt(n)) = (per-period Sharpe) * sqrt(n). With
n = P * years and per-period Sharpe = SR / sqrt(P), the P cancels:

    t = SR * sqrt(years)    =>    years = (t / SR)^2

Time O(n), space O(n) for the active-return list (O(1) for sharpe itself).
"""
import math


def sharpe(returns, periods_per_year):
    n = len(returns)
    if n < 2 or min(returns) == max(returns):
        return None
    mean = math.fsum(returns) / n
    var = math.fsum((r - mean) ** 2 for r in returns) / (n - 1)
    return mean / math.sqrt(var) * math.sqrt(periods_per_year)


def information_ratio(portfolio, benchmark, periods_per_year):
    active = [p - b for p, b in zip(portfolio, benchmark)]
    return sharpe(active, periods_per_year)


def years_needed(annual_sharpe, t_stat):
    if annual_sharpe <= 0:
        return None
    return (t_stat / annual_sharpe) ** 2
