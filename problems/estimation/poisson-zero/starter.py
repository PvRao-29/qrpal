def rb_zero(xs: list) -> float:
    """Rao-Blackwellised estimate of P(X = 0) = e^-lambda from a Poisson sample, or None if xs is empty."""
    pass


def zero_estimator_variances(lam: float, n: int) -> list:
    """[Var of the indicator 1{X_1 = 0}, Var of the Rao-Blackwellised estimator, Cramer-Rao bound]."""
    pass


def rb_pk(xs: list, k: int) -> float:
    """Follow-up: Rao-Blackwellised estimate of P(X = k), or None if xs is empty."""
    pass
