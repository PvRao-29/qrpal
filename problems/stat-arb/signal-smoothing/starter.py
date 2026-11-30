def ema_ic_retained(rho: float, lam: float) -> float:
    """corr(e_t, s_t): the fraction of the signal's IC that the EMA keeps."""
    pass


def ema_autocorr(rho: float, lam: float) -> float:
    """The lag-1 autocorrelation of the smoothed signal."""
    pass


def ema_turnover_ratio(rho: float, lam: float) -> float:
    """sd of the daily change of the standardised smoothed signal over that of the standardised raw signal."""
    pass


def lambda_for_turnover(rho: float, ratio: float) -> float:
    """Follow-up: the smoothing lam in [0, 1) that cuts the turnover ratio to `ratio`; None if impossible."""
    pass
