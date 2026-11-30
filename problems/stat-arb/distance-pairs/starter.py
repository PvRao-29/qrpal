def normalised_path(prices: list) -> list:
    """Each price divided by the first one; None if undefined."""
    pass


def ssd(prices_a: list, prices_b: list) -> float:
    """Sum of squared differences between the two normalised paths."""
    pass


def closest_pairs(prices: list, k: int) -> list:
    """The k index pairs [i, j] (i < j) with the smallest SSD, smallest first, ties by (i, j)."""
    pass


def divergence_positions(prices_a: list, prices_b: list, formation: int, threshold: float) -> list:
    """Follow-up: positions in {-1, 0, 1} for t = formation..n-1 from the divergence rule; None if undefined."""
    pass
