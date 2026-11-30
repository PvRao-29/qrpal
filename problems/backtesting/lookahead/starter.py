def strategy_returns(signal: list, returns: list, lag: int, cost: float) -> list:
    """Net PnL per period: position_t = sign(signal[t - lag]), cost charged on each change of position."""
    pass


def turnover(signal: list, lag: int) -> float:
    """Follow-up: average units traded per period, starting from a flat position."""
    pass


def breakeven_cost(signal: list, returns: list, lag: int) -> float:
    """Follow-up: cost per unit traded that makes total net PnL zero; None if the strategy never trades."""
    pass
