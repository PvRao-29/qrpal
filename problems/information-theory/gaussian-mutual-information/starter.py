def mi_bits(rho: float) -> float:
    """I(X;Y) in bits for a bivariate normal with correlation rho; None if it is infinite."""
    pass


def noisy_signal_mi_bits(signal_var: float, noise_var: float) -> float:
    """I(X;Y) in bits for Y = X + N, X ~ N(0, signal_var), N ~ N(0, noise_var) independent; None if infinite."""
    pass


def gaussian_mi_bits(cov: list, k: int) -> float:
    """Follow-up: I(X;Y) in bits, X = the first k coordinates of a normal vector with covariance cov, Y = the rest."""
    pass
