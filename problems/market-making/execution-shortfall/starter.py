def optimal_duration(a: float, b: float) -> float:
    """The duration T > 0 that minimises a / T + b * T."""
    pass


def min_shortfall(a: float, b: float) -> float:
    """The smallest achievable value of a / T + b * T."""
    pass


def best_duration(impact: list, alpha_loss: list) -> int:
    """Follow-up 1: 1-based index minimising impact[i] + alpha_loss[i]; ties go to the smallest index."""
    pass


def impact_exponent(sizes: list, impacts: list) -> float:
    """Follow-up 2: slope of the least-squares line of log(impact) on log(size). None if undefined."""
    pass
