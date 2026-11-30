def optimal_schedule(X: float, N: int, eta: float, sigma: float, lam: float) -> list:
    """Holdings [x_0, ..., x_N] that minimise impact cost + lam * variance, with x_0 = X and x_N = 0."""
    pass


def schedule_cost(X: float, N: int, eta: float, sigma: float, lam: float) -> list:
    """Follow-up: [expected impact cost, variance] of the optimal schedule."""
    pass


def twap_cost(X: float, N: int, eta: float, sigma: float) -> list:
    """Follow-up: [expected impact cost, variance] of selling X / N in every period."""
    pass
