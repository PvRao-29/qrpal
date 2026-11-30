def filter_level(ys: list, q: float, r: float, m0: float, p0: float) -> list:
    """[[m_t, P_t], ...]: mean and variance of the current level given the observations so far. O(n)."""
    pass


def steady_state_gain(q: float, r: float) -> float:
    """Follow-up 1: the limiting weight on the newest observation (the equivalent EMA alpha)."""
    pass


def log_likelihood(ys: list, q: float, r: float, m0: float, p0: float) -> float:
    """Follow-up 2: natural log of the joint density of the observations under the model."""
    pass
