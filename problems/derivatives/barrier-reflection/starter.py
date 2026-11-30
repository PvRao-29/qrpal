def down_and_out_call(S: float, K: float, B: float, T: float, r: float, q: float, sigma: float) -> float:
    """Call that dies if the spot ever touches B < S before T (continuous monitoring, no rebate)."""
    pass


def down_and_in_call(S: float, K: float, B: float, T: float, r: float, q: float, sigma: float) -> float:
    """Call that comes alive only if the spot touches B before T."""
    pass


def barrier_hit_prob(S: float, B: float, T: float, r: float, q: float, sigma: float) -> float:
    """Follow-up: risk-neutral probability that the minimum of S over [0, T] is at or below B."""
    pass
