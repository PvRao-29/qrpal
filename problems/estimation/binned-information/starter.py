def binned_information(cuts: list, mu: float, sigma: float) -> float:
    """Fisher information about mu in one observation of which bin a N(mu, sigma^2) draw fell in."""
    pass


def binned_information_matrix(cuts: list, mu: float, sigma: float) -> list:
    """Follow-up: the 2x2 Fisher information matrix for (mu, sigma) from one binned observation."""
    pass


def binned_crb(cuts: list, mu: float, sigma: float, n: int) -> list:
    """Follow-up: [bound on Var of unbiased mu estimators with sigma known, the same with sigma unknown]."""
    pass
