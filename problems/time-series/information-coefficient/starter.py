def ic(signal: list, fwd_returns: list) -> float:
    """Pearson correlation of signal and forward returns; None if fewer than 2 points or either is constant."""
    pass


def rank_ic(signal: list, fwd_returns: list) -> float:
    """Follow-up: Spearman correlation (average ranks for ties); None in the same cases as ic."""
    pass


def ic_decay(signal: list, returns: list, max_lag: int) -> list:
    """Follow-up: for lag = 1..max_lag, Pearson correlation of signal[t] with returns[t + lag] (None if undefined)."""
    pass
