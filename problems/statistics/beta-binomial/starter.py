def posterior_mean(a: float, b: float, k: int, n: int) -> float:
    """Posterior mean of the heads probability: Beta(a, b) prior, then k heads in n flips."""
    pass


def prob_next_all_heads(a: float, b: float, k: int, n: int, m: int) -> float:
    """Follow-up: posterior predictive probability that the next m flips are all heads."""
    pass


def credible_mass_above(a: int, b: int, k: int, n: int, x: float) -> float:
    """Follow-up: posterior probability that the heads probability exceeds x (a and b are positive integers)."""
    pass
