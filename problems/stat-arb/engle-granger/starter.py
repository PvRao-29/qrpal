def adf_stat(series: list, lags: int) -> float:
    """ADF t-statistic of gamma in de_t = gamma e_{t-1} + sum_j delta_j de_{t-j} (no constant); None if undefined."""
    pass


def engle_granger(y: list, x: list, lags: int) -> list:
    """[beta, alpha, t]: OLS of y on (1, x), then adf_stat of the residuals; None if undefined."""
    pass


def adf_stat_const(series: list, lags: int) -> float:
    """Follow-up: the same statistic with a constant added to the ADF regression."""
    pass
