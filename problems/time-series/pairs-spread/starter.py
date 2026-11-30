def hedge_ratio(y: list, x: list) -> float:
    """OLS slope of y on x with an intercept, on all the data; None if undefined."""
    pass


def spread(y: list, x: list) -> list:
    """Residuals y_t - a - b x_t of that fit; None if undefined."""
    pass


def spread_half_life(y: list, x: list) -> float:
    """Half-life ln 2 / (-ln phi_hat) of the spread's AR(1) fit (fit-ar1 conventions); None unless 0 < phi_hat < 1."""
    pass


def rolling_hedge_signal(y: list, x: list, window: int, entry_z: float) -> list:
    """Follow-up: positions in {-1, 0, 1} from a trailing-window hedge ratio and z-score, no look-ahead."""
    pass
