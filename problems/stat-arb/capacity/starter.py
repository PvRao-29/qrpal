def impact_coefficient(trade_fracs: list, vols: list, volumes: list, y_coef: float, rebalances: float) -> float:
    """K such that the annual impact cost at AUM A is K * A^1.5."""
    pass


def capacity(alpha: float, linear_cost: float, k: float) -> list:
    """[A*, net P&L at A*, break-even AUM] for net(A) = (alpha - linear_cost) A - k A^1.5; None if never profitable."""
    pass


def allocate(aum: float, alphas: list, ks: list) -> list:
    """Follow-up: dollars per strategy maximising sum (a_i x_i - k_i x_i^1.5), with sum x = aum and x >= 0."""
    pass
