"""Execution shortfall: impact against alpha loss.

Continuous: f(T) = a / T + b T, f'(T) = -a / T^2 + b = 0 at T* = sqrt(a / b), where the two terms are equal
(each sqrt(a b)), so the minimum is 2 sqrt(a b).  (AM-GM gives the same thing without calculus.)

Discrete: add the two curves and take the first index of the minimum.

Impact exponent: if impact = c * size^beta then log(impact) = log(c) + beta * log(size), so beta is the OLS
slope of log(impact) on log(size): Sxy / Sxx. Any log base gives the same slope.

Time O(n), space O(n).
"""
import math


def optimal_duration(a, b):
    return math.sqrt(a / b)


def min_shortfall(a, b):
    return 2 * math.sqrt(a * b)


def best_duration(impact, alpha_loss):
    best, best_cost = 1, impact[0] + alpha_loss[0]
    for i in range(1, len(impact)):
        cost = impact[i] + alpha_loss[i]
        if cost < best_cost:                 # strict: ties keep the shorter duration
            best, best_cost = i + 1, cost
    return best


def impact_exponent(sizes, impacts):
    if len(set(sizes)) < 2:
        return None
    xs = [math.log(s) for s in sizes]
    ys = [math.log(v) for v in impacts]
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    return sxy / sxx
