"""Expected values by integration.

E[g(X)] = integral of g(x) * density(x). Split the integral wherever g changes its formula.

max(U, c), U uniform on (0, 1), 0 < c < 1: the value is c on [0, c] and u on [c, 1]:
    c * c + (1 - c^2) / 2 = (1 + c^2) / 2.      For c <= 0 it is E[U] = 1/2; for c >= 1 it is c.

|U - c|, 0 < c < 1: two triangles, c^2 / 2 + (1 - c)^2 / 2 = c^2 - c + 1/2.
    Outside (0, 1) the sign never changes: |1/2 - c|.

min(X, t), X exponential with rate lam: integrate the survival function up to t,
    integral_0^t e^(-lam x) dx = (1 - e^(-lam t)) / lam.

Tail formula for X >= 0: E[X] = integral_0^inf P(X > x) dx. For a step survival curve that is the sum of
rectangle areas survival[i] * (times[i+1] - times[i]).

Time O(1), and O(len(times)) for the step curve; space O(1).
"""
import math


def uniform_expected_max(c: float) -> float:
    if c <= 0:
        return 0.5
    if c >= 1:
        return float(c)
    return (1 + c * c) / 2


def uniform_expected_abs(c: float) -> float:
    if c <= 0 or c >= 1:
        return abs(0.5 - c)
    return c * c - c + 0.5


def exp_expected_min(lam: float, t: float) -> float:
    return -math.expm1(-lam * t) / lam


def expected_from_survival(times: list, survival: list) -> float:
    total = 0.0
    for i in range(len(times) - 1):
        total += survival[i] * (times[i + 1] - times[i])
    return total
