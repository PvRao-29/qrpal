def ols_hedge(y: list, x: list) -> float:
    """Slope of the OLS regression of y on x (with an intercept); None if undefined."""
    pass


def reverse_hedge(y: list, x: list) -> float:
    """1 / (slope of the OLS regression of x on y); None if undefined."""
    pass


def tls_hedge(y: list, x: list) -> float:
    """Slope of the total-least-squares (orthogonal) line of y against x; None if undefined."""
    pass


def rma_hedge(y: list, x: list) -> float:
    """Follow-up: total least squares on standardised data, mapped back to units of y per unit of x."""
    pass
