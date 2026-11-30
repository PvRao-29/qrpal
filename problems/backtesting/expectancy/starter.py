def expectancy(p: float, avg_win: float, avg_loss: float) -> float:
    """Average PnL per bet: win avg_win with probability p, lose avg_loss otherwise."""
    pass


def breakeven_hit_rate(avg_win: float, avg_loss: float) -> float:
    """The hit rate at which the expectancy is zero."""
    pass


def sharpe_per_bet(p: float, avg_win: float, avg_loss: float) -> float:
    """Follow-up: mean over standard deviation of one two-outcome bet; None if the sd is zero."""
    pass


def annual_sharpe_from_bets(p: float, avg_win: float, avg_loss: float, bets_per_year: float) -> float:
    """Follow-up: Sharpe ratio of the sum of bets_per_year independent bets; None if the sd is zero."""
    pass
