def ridge(X: list, y: list, lam: float) -> list:
    """Ridge coefficients: the b minimising ||y - X b||^2 + lam * ||b||^2 (no intercept, no standardisation)."""
    pass


def ridge_df(X: list, lam: float) -> float:
    """Follow-up: effective degrees of freedom, the trace of the matrix that maps y to the ridge fitted values."""
    pass
