def rn_density(strikes: list, calls: list, r: float, T: float) -> list:
    """e^{rT} C''(K_i) at every interior strike, from the quadratic through three neighbouring quotes."""
    pass


def rn_tail(strikes: list, calls: list, r: float, T: float) -> list:
    """-e^{rT} C'(K_i) at every interior strike."""
    pass


def price_payoff(strikes: list, calls: list, r: float, T: float, values: list) -> float:
    """Follow-up: e^{-rT} sum_i g(K_i) f_i (K_{i+1} - K_{i-1}) / 2 over the interior strikes."""
    pass
