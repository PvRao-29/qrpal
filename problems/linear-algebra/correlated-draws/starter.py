def correlate(cov: list, z: list) -> list:
    """L z, where L is the lower-triangular Cholesky factor of cov (cov = L L', positive diagonal)."""
    pass


def mahalanobis(x: list, mu: list, cov: list) -> float:
    """Follow-up: sqrt((x - mu)' cov^-1 (x - mu)), computed with a triangular solve, not an inverse."""
    pass


def whiten(cov: list, x: list) -> list:
    """Follow-up: L^-1 x, the independent unit-variance draws that correlate(cov, .) would turn into x."""
    pass
