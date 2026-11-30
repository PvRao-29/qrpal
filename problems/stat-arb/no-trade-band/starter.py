def no_trade_bands(P: list, alphas: list, gamma: float, cost: float, max_pos: int, horizon: int) -> list:
    """For the first period (horizon periods to go): [lo, hi] per signal state, the positions from which not
    trading is optimal."""
    pass


def optimal_value(P: list, alphas: list, gamma: float, cost: float, max_pos: int, horizon: int, s0: int, x0: int) -> float:
    """The optimal expected total reward over the horizon, starting in state s0 with position x0."""
    pass
