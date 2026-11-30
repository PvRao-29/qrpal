def ar1_mean(c: float, phi: float) -> float:
    """Stationary mean of Y_t = c + phi * Y_{t-1} + eps_t, or None if |phi| >= 1."""
    pass


def ar1_variance(phi: float, sigma: float) -> float:
    """Stationary variance when the shocks have standard deviation sigma, or None if |phi| >= 1."""
    pass


def ar1_autocorr(phi: float, h: int) -> float:
    """Stationary correlation between Y_t and Y_{t+h} (h >= 0), or None if |phi| >= 1."""
    pass


def half_life(phi: float) -> float:
    """Follow-up: lag at which the expected deviation from the mean has halved; None unless 0 < phi < 1."""
    pass


def forecast(c: float, phi: float, y_now: float, h: int) -> float:
    """Follow-up: E[Y_{t+h} | Y_t = y_now] for any phi, including phi = 1."""
    pass
