def kalman_beta(y: list, x: list, q: float, r: float, beta0: float, p0: float) -> list:
    """[[b_1..b_n], [P_1..P_n]]: filtered mean and variance of the hedge ratio after each observation. O(n)."""
    pass


def innovations(y: list, x: list, q: float, r: float, beta0: float, p0: float) -> list:
    """Follow-up: standardised one-step prediction errors (y_t - forecast) / sqrt(forecast variance)."""
    pass
