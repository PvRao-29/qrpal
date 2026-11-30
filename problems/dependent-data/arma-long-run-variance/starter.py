def arma11_autocov(phi: float, theta: float, sigma: float, lag: int) -> float:
    """Autocovariance at lag `lag` of the stationary ARMA(1,1); None if |phi| >= 1."""
    pass


def arma11_long_run_variance(phi: float, theta: float, sigma: float) -> float:
    """Sum of all autocovariances (lags -inf..inf); None if |phi| >= 1."""
    pass


def arma11_spectral_density(phi: float, theta: float, sigma: float, omega: float) -> float:
    """Follow-up: f(omega) = (1 / 2 pi) sum_k gamma_k e^{-i k omega}; None if |phi| >= 1."""
    pass


def arma_long_run_variance(phis: list, thetas: list, sigma: float) -> float:
    """Follow-up: long-run variance of an ARMA(p, q); None if the AR part is not stationary."""
    pass
