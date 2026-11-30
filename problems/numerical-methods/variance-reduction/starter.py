import math


def antithetic_estimate(kind: str, param, us: list) -> float:
    """Mean over the given uniforms of (f(u) + f(1 - u)) / 2."""
    pass


def control_variate_estimate(kind: str, param, us: list) -> float:
    """mean f(u) - beta_hat (mean u - 1/2), with beta_hat the sample regression slope of f(u) on u."""
    pass


def antithetic_vrf(kind: str, param) -> float:
    """Follow-up: Var f(U) / (2 Var((f(U) + f(1-U)) / 2)), exactly; None if undefined."""
    pass


def control_vrf(kind: str, param) -> float:
    """Follow-up: 1 / (1 - Corr(f(U), U)^2), exactly; None if undefined."""
    pass
