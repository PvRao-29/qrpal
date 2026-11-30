def sharpe_std_error(sr: float, skew: float, kurt: float, t: float) -> float:
    """Standard deviation of an estimated per-period Sharpe ratio from t returns with this skewness and kurtosis."""
    pass


def psr(sr: float, benchmark_sr: float, skew: float, kurt: float, t: float) -> float:
    """Probabilistic Sharpe ratio: Phi((sr - benchmark_sr) / standard error)."""
    pass


def psr_from_returns(returns: list, benchmark_sr: float) -> float:
    """PSR with sr (sample sd), skewness and kurtosis (population moments) estimated from the returns; None if undefined."""
    pass


def min_track_record(sr: float, benchmark_sr: float, skew: float, kurt: float, z: float) -> float:
    """Follow-up: number of observations at which the PSR reaches Phi(z); None if sr <= benchmark_sr."""
    pass
