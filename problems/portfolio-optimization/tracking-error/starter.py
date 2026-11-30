def tracking_error(weights: list, bench: list, cov: list) -> float:
    """Ex-ante tracking error of the portfolio against the benchmark."""
    pass


def information_ratio(weights: list, bench: list, mu: list, cov: list) -> float:
    """Ex-ante information ratio (expected active return over tracking error), or None."""
    pass


def best_active(mu: list, cov: list, te_target: float) -> list:
    """Follow-up: zero-sum active weights with tracking error te_target and the highest expected active return."""
    pass


def realised_tracking(port_returns: list, bench_returns: list, periods_per_year: float) -> list:
    """Follow-up: [annualised tracking error, annualised information ratio] from return series, or None."""
    pass
