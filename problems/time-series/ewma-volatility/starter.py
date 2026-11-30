def ewma_variance(returns: list, lam: float, init: float) -> list:
    """[sigma2_0, ..., sigma2_{n-1}]: entry t forecasts Var(r_t) from r_0..r_{t-1} only."""
    pass


def ewma_vol_forecast(returns: list, lam: float, init: float, periods_per_year: float) -> float:
    """Annualised volatility forecast for the next, unseen return: sqrt(periods_per_year * sigma2_n)."""
    pass


def garch_variance(returns: list, omega: float, alpha: float, beta: float, init: float) -> list:
    """Follow-up: GARCH(1,1) variance forecasts, aligned like ewma_variance."""
    pass


def garch_long_run(omega: float, alpha: float, beta: float) -> float:
    """Follow-up: unconditional variance of the stationary process; None if alpha + beta >= 1."""
    pass


def garch_forecast(omega: float, alpha: float, beta: float, sigma2_next: float, h: int) -> float:
    """Follow-up: E_t[sigma2_{t+h}] given sigma2_{t+1} = sigma2_next (h >= 1)."""
    pass
