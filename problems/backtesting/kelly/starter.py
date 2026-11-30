def kelly_binary(p: float, b: float) -> float:
    """Growth-optimal stake when you win b per unit staked with probability p, else lose the stake (never negative)."""
    pass


def kelly_two_outcome(p: float, gain: float, loss: float) -> float:
    """Growth-optimal fraction for a return of +gain with probability p and -loss otherwise (never negative)."""
    pass


def kelly_continuous(mu: float, sigma: float) -> float:
    """Growth-optimal fraction for an asset with drift mu and volatility sigma (may be negative)."""
    pass


def empirical_kelly(returns: list) -> float:
    """Follow-up: f >= 0 maximising the mean of log(1 + f * r); 0.0 if the mean is <= 0, None if unbounded."""
    pass
