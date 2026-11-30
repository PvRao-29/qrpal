def exchange_option(S1: float, S2: float, T: float, q1: float, q2: float, sigma1: float, sigma2: float,
                    rho: float) -> float:
    """Price of the payoff max(S1_T - S2_T, 0)."""
    pass


def exchange_deltas(S1: float, S2: float, T: float, q1: float, q2: float, sigma1: float, sigma2: float,
                    rho: float) -> list:
    """[dV/dS1, dV/dS2]."""
    pass


def best_of_two(S1: float, S2: float, T: float, q1: float, q2: float, sigma1: float, sigma2: float,
                rho: float) -> float:
    """Follow-up: price of max(S1_T, S2_T)."""
    pass
