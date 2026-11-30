def replicate(xs: list, ys: list, final_slope: float) -> list:
    """[bonds, shares, [calls at xs[1..m]]] paying the piecewise-linear payoff exactly."""
    pass


def replication_price(xs: list, ys: list, final_slope: float, S: float, T: float, r: float, q: float,
                      calls: list) -> float:
    """Today's price of the replicating portfolio, given the call prices at xs[1..m]."""
    pass


def replicate_puts(xs: list, ys: list, final_slope: float) -> list:
    """Follow-up: [bonds, shares, [puts at xs[1..m]]]."""
    pass
