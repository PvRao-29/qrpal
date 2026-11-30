"""Trapezoid and Simpson rules.

Split [a, b] into n panels of width h = (b - a) / n with nodes x_i = a + i h.

Trapezoid: join neighbouring nodes with straight lines. Each interior node is shared by two panels:

    T = h * [ f(x_0)/2 + f(x_1) + ... + f(x_{n-1}) + f(x_n)/2 ].            error ~ h^2

Simpson: fit a parabola through each pair of panels (three nodes). One pair integrates to
(h / 3) (f_0 + 4 f_1 + f_2); adding the pairs gives weights 1, 4, 2, 4, ..., 2, 4, 1:

    S = (h / 3) * [ f(x_0) + 4 (odd nodes) + 2 (even interior nodes) + f(x_n) ].   error ~ h^4

The parabola rule is exact for cubics as well, because the error of x^3 over a pair of panels is odd about the
middle node and cancels. Simpson needs an even number of panels.

Time O(n * degree), space O(1).
"""
import math


def _poly(coeffs, x):
    f = 0.0
    for c in coeffs:
        f = f * x + c
    return f


def _trapezoid(f, a, b, n):
    h = (b - a) / n
    total = (f(a) + f(b)) / 2
    for i in range(1, n):
        total += f(a + i * h)
    return total * h


def _simpson(f, a, b, n):
    if n < 2 or n % 2:
        return None
    h = (b - a) / n
    total = f(a) + f(b)
    for i in range(1, n):
        total += (4 if i % 2 else 2) * f(a + i * h)
    return total * h / 3


def trapezoid(coeffs: list, a: float, b: float, n: int) -> float:
    return _trapezoid(lambda x: _poly(coeffs, x), a, b, n)


def simpson(coeffs: list, a: float, b: float, n: int) -> float:
    return _simpson(lambda x: _poly(coeffs, x), a, b, n)


def normal_prob(a: float, b: float, n: int) -> float:
    return _simpson(lambda x: math.exp(-x * x / 2) / math.sqrt(2 * math.pi), a, b, n)
