def after_duplication(beta: float, se: float, n: int, p: int, copies: int) -> list:
    """[beta_new, se_new, t_new] reported by OLS when the n-row data set is stacked `copies` times."""
    pass


def r2_after_duplication(r2: float, copies: int) -> float:
    """Follow-up: the R^2 reported on the stacked data, given the R^2 on the original data."""
    pass


def adjusted_r2(r2: float, n: int, p: int) -> float:
    """Follow-up: adjusted R^2 for n rows and p estimated coefficients (intercept included)."""
    pass
