def reservation_price(mid: float, q: float, gamma: float, sigma: float, time_left: float) -> float:
    """The price the maker's quotes are centred on, given inventory q."""
    pass


def optimal_spread(gamma: float, sigma: float, time_left: float, k: float) -> float:
    """Ask minus bid. Must be accurate for tiny gamma, and return the limit when gamma == 0."""
    pass


def quotes(mid: float, q: float, gamma: float, sigma: float, time_left: float, k: float) -> list:
    """[bid, ask]: the optimal spread centred on the reservation price."""
    pass


def skew_to_flatten(q: float, gamma: float, sigma: float, time_left: float) -> float:
    """Quote midpoint minus market mid (negative when long)."""
    pass


def best_distance_exponential(k: float) -> float:
    """Follow-up: the distance that maximises delta * A * exp(-k * delta)."""
    pass


def best_distance_power(delta0: float, beta: float) -> float:
    """Follow-up: the distance that maximises delta * A * (1 + delta / delta0) ** (-beta), beta > 1."""
    pass
