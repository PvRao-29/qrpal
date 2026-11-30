def vif(X: list) -> list:
    """Variance inflation factor of every column of X (rows are observations); None if any column is an
    exact linear combination of the others and the intercept."""
    pass


def se_inflation(rho: float) -> float:
    """Follow-up: factor by which each coefficient's standard error grows when two standardised regressors
    have correlation rho instead of 0. None if |rho| = 1."""
    pass


def coef_correlation(rho: float) -> float:
    """Follow-up: correlation between the two coefficient estimates. None if |rho| = 1."""
    pass
