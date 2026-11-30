def lw_shrinkage(X: list) -> float:
    """Ledoit-Wolf shrinkage intensity delta for the data X (T rows of N numbers)."""
    pass


def lw_covariance(X: list) -> list:
    """delta * m * I + (1 - delta) * S, as an N x N list of rows."""
    pass


def lw_condition_number(X: list) -> float:
    """Follow-up: largest over smallest eigenvalue of the shrunk matrix, or None if it is singular."""
    pass
