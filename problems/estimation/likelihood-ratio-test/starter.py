def chi2_sf(x: float, df: int) -> float:
    """P(chi-squared with df degrees of freedom >= x)."""
    pass


def poisson_rate_lrt(counts: list, exposures: list) -> list:
    """[2 log likelihood ratio, degrees of freedom, p-value] for 'every group has the same Poisson rate'."""
    pass


def independence_lrt(table: list) -> list:
    """Follow-up: [G statistic, degrees of freedom, p-value] for independence of rows and columns."""
    pass
