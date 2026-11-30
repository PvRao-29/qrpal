def em_two_coins(heads: list, flips: list, theta_a: float, theta_b: float, iterations: int) -> list:
    """[theta_a, theta_b] after exactly `iterations` EM iterations (each coin equally likely per session)."""
    pass


def em_log_likelihood(heads: list, flips: list, theta_a: float, theta_b: float) -> float:
    """Follow-up: log-probability of the recorded head counts under the equal-weight two-coin mixture."""
    pass


def em_two_coins_weighted(heads: list, flips: list, theta_a: float, theta_b: float, weight_a: float, iterations: int) -> list:
    """Follow-up: [theta_a, theta_b, weight_a] after `iterations` EM iterations that also update P(coin A)."""
    pass
