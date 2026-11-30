def bounce_autocov(spread: float) -> float:
    """Cov(d_t, d_(t-1)) of successive trade-price changes when each trade is at mid +/- spread/2, independently."""
    pass


def roll_spread(prices: list) -> float:
    """The spread implied by the sample first-order autocovariance of price changes. None if it is >= 0 or n < 3."""
    pass


def change_autocorr(spread: float, sigma: float) -> float:
    """Follow-up: Corr(d_t, d_(t-1)) when the mid also moves by a zero-mean innovation with sd sigma per trade."""
    pass
