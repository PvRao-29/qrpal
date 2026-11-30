def risk_neutral_prob(u: float, d: float, r: float, dt: float):
    """q = probability of the up move under the risk-neutral measure, or None if there is an arbitrage."""
    pass


def one_step_price(S: float, K: float, u: float, d: float, r: float, dt: float, kind: str):
    """[price, shares, cash] of the replicating portfolio, or None if there is an arbitrage."""
    pass


def two_step_price(S: float, K: float, u: float, d: float, r: float, dt: float, kind: str, american: bool):
    """Follow-up: price on a recombining two-step tree, European or American."""
    pass
