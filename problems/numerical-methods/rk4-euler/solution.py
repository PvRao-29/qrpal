"""Euler and classical Runge-Kutta, and backward Euler for a stiff equation.

Euler: y <- y + h f(t, y). Local error O(h^2), global error O(h).
RK4:  k1 = f(t, y), k2 = f(t + h/2, y + h k1 / 2), k3 = f(t + h/2, y + h k2 / 2), k4 = f(t + h, y + h k3),
      y <- y + h (k1 + 2 k2 + 2 k3 + k4) / 6. It matches the Taylor series to h^4: global error O(h^4).

Stability on y' = -lam y: Euler multiplies by 1 - h lam each step, so it blows up (oscillating) once h lam > 2,
however smooth the true solution. RK4 multiplies by 1 - z + z^2/2 - z^3/6 + z^4/24 (z = h lam), stable up to
z ~ 2.785. Backward Euler, y_{k+1} = y_k + h f(t_{k+1}, y_{k+1}), multiplies by 1 / (1 + z): stable for every
h > 0. For the forced decay y' = -lam (y - cos t) it is linear in y_{k+1}:
    y_{k+1} = (y_k + h lam cos t_{k+1}) / (1 + h lam).

Time O(steps * dim), space O(dim).
"""
import math


def _rhs(system, p):
    if system == "decay":
        lam = p[0]
        return lambda t, y: [-lam * (y[0] - math.cos(t))]
    if system == "logistic":
        r, K = p
        return lambda t, y: [r * y[0] * (1 - y[0] / K)]
    if system == "oscillator":
        w2 = p[0] * p[0]
        return lambda t, y: [y[1], -w2 * y[0]]
    if system == "lotka":
        a, b, g, d = p
        return lambda t, y: [a * y[0] - b * y[0] * y[1], d * y[0] * y[1] - g * y[1]]
    raise ValueError(system)


def euler(system: str, params: list, y0: list, t1: float, steps: int) -> list:
    f, y, h = _rhs(system, params), [float(v) for v in y0], t1 / steps
    for k in range(steps):
        t = k * h
        y = [a + h * b for a, b in zip(y, f(t, y))]
    return y


def rk4(system: str, params: list, y0: list, t1: float, steps: int) -> list:
    f, y, h = _rhs(system, params), [float(v) for v in y0], t1 / steps
    for k in range(steps):
        t = k * h
        k1 = f(t, y)
        k2 = f(t + h / 2, [a + h / 2 * b for a, b in zip(y, k1)])
        k3 = f(t + h / 2, [a + h / 2 * b for a, b in zip(y, k2)])
        k4 = f(t + h, [a + h * b for a, b in zip(y, k3)])
        y = [a + h / 6 * (b1 + 2 * b2 + 2 * b3 + b4) for a, b1, b2, b3, b4 in zip(y, k1, k2, k3, k4)]
    return y


def backward_euler_decay(lam: float, y0: float, t1: float, steps: int) -> float:
    h, y = t1 / steps, float(y0)
    for k in range(steps):
        y = (y + h * lam * math.cos((k + 1) * h)) / (1 + h * lam)
    return y
