def kelly_weights(mu: list, cov: list, rf: float) -> list:
    """Growth-optimal fractions of wealth in each asset (the rest in cash), or None."""
    pass


def growth_rate(weights: list, mu: list, cov: list, rf: float) -> float:
    """Long-run growth rate of log wealth for constant fractions weights."""
    pass


def fractional_kelly_growth(mu: list, cov: list, rf: float, fraction: float) -> float:
    """Growth rate when holding fraction times the Kelly weights, or None."""
    pass


def drawdown_probability(mu: list, cov: list, rf: float, fraction: float, level: float) -> float:
    """Follow-up: probability that wealth ever falls to level times its starting value, or None."""
    pass
