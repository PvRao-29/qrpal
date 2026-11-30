import math


def euler(system: str, params: list, y0: list, t1: float, steps: int) -> list:
    """The state at t1 after `steps` equal Euler steps from y(0) = y0."""
    pass


def rk4(system: str, params: list, y0: list, t1: float, steps: int) -> list:
    """The state at t1 after `steps` equal classical Runge-Kutta steps from y(0) = y0."""
    pass


def backward_euler_decay(lam: float, y0: float, t1: float, steps: int) -> float:
    """Follow-up: y(t1) for y' = -lam (y - cos t) by `steps` backward (implicit) Euler steps."""
    pass
