def no_trade_band(mu: float, sigma: float, gamma: float, cost_buy: float, cost_sell: float) -> list:
    """[lo, hi]: the positions from which it is optimal not to trade."""
    pass


def rebalance(x: float, mu: float, sigma: float, gamma: float, cost_buy: float, cost_sell: float, impact: float) -> float:
    """The optimal new position, starting from x."""
    pass


def rebalance_path(x0: float, mus: list, sigma: float, gamma: float, cost_buy: float, cost_sell: float, impact: float) -> dict:
    """Follow-up: {"positions", "turnover", "cost"} when the one-period rule is applied each period."""
    pass
