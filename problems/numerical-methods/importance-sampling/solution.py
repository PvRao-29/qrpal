"""Importance sampling for p = P(Z > c) with a shifted normal proposal N(theta, 1).

Weight. The likelihood ratio of N(0,1) to N(theta,1) at x is phi(x) / phi(x - theta) = exp(-theta x + theta^2/2),
so with X ~ N(theta, 1) the estimator 1{X > c} exp(-theta X + theta^2/2) is unbiased for p.

Second moment. E_theta[1{X > c} w(X)^2] = int_c^inf w(x)^2 phi(x - theta) dx = int_c^inf w(x) phi(x) dx
  = e^{theta^2/2} int_c^inf e^{-theta x} phi(x) dx = e^{theta^2} int_c^inf phi(x + theta) dx = e^{theta^2} Q(c + theta),
with Q the upper tail. Relative variance per sample:
    r(theta) = e^{theta^2} Q(c + theta) / Q(c)^2 - 1.
Q(x) = erfc(x / sqrt 2) / 2 keeps full relative precision in the tail (1 - Phi(x) does not), and the ratio is formed
in logs so that e^{theta^2} never overflows.

Optimal shift. d/dtheta log(e^{theta^2} Q(c + theta)) = 2 theta - lambda(c + theta), where lambda(x) =
phi(x)/Q(x) is the inverse Mills ratio. lambda' is in (0, 1), so 2 theta - lambda(c + theta) is strictly
increasing: one root, bracketed by [0, c + 2], found by bisection to full precision. (Minimising r by comparing
its values would only locate the minimum to about sqrt(machine epsilon).)

Time O(n) for the estimate, O(1) and O(60) erfc calls for the others.
"""
import math

_SQ2 = math.sqrt(2.0)


def _log_q(x):
    return math.log(0.5 * math.erfc(x / _SQ2))


def _mills(x):
    return math.sqrt(2 / math.pi) * math.exp(-x * x / 2) / math.erfc(x / _SQ2)


def is_estimate(c: float, theta: float, zs: list) -> float:
    total = 0.0
    for z in zs:
        x = theta + z
        if x > c:
            total += math.exp(-theta * x + theta * theta / 2)
    return total / len(zs)


def is_relative_variance(c: float, theta: float) -> float:
    log_ratio = theta * theta + _log_q(c + theta) - 2 * _log_q(c)
    return math.expm1(log_ratio)


def optimal_theta(c: float) -> float:
    lo, hi = 0.0, c + 2.0
    while True:
        mid = (lo + hi) / 2
        if mid <= lo or mid >= hi:
            return mid
        if 2 * mid - _mills(c + mid) < 0:
            lo = mid
        else:
            hi = mid
