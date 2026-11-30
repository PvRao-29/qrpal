def prob_hit_upper(a: float, b: float, mu: float, sigma: float) -> float:
    """Probability that X_t = mu*t + sigma*W_t, started at 0, reaches +a before -b."""
    pass


def expected_exit_time(a: float, b: float, mu: float, sigma: float) -> float:
    """Expected time until X_t = mu*t + sigma*W_t, started at 0, first hits +a or -b."""
    pass


def prob_max_exceeds(a: float, t: float, sigma: float) -> float:
    """Follow-up: probability that the maximum of sigma*W_s over 0 <= s <= t is at least a (no drift)."""
    pass
