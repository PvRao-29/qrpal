def ema(values: list, alpha: float) -> list:
    """Exponential moving average: e_0 = x_0, e_t = e_{t-1} + alpha * (x_t - e_{t-1}). [] for empty input."""
    pass


def alpha_from_half_life(h: float) -> float:
    """Follow-up 1: the alpha for which an observation's weight halves every h steps."""
    pass


def ema_irregular(values: list, times: list, tau: float) -> list:
    """Follow-up 2: EMA on irregular timestamps; the new observation gets weight 1 - exp(-(t_now - t_prev) / tau)."""
    pass
