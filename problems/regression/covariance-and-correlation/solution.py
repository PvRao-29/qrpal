"""Covariance and correlation, and what a change of units does to them.

    cov(x, y)  = Sxy / (n - 1),   Sxy = sum (x_i - xbar)(y_i - ybar)
    corr(x, y) = cov / (s_x s_y) = Sxy / sqrt(Sxx * Syy)        (the n - 1 factors cancel)

Affine maps. Deviations from the mean ignore shifts and scale linearly:
(aX + b) - mean = a (X - mean). Hence

    Cov(aX + b, cY + d) = a c Cov(X, Y),     sd(aX + b) = |a| sd(X)
    Corr(aX + b, cY + d) = a c / (|a| |c|) * Corr(X, Y) = sign(a c) * Corr(X, Y)

and the correlation is undefined when a or c is 0 (one side is a constant).

Time O(n), space O(1).
"""
import math


def covariance(x: list, y: list) -> float:
    n = len(x)
    if n < 2:
        return None
    mx = sum(x) / n
    my = sum(y) / n
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (n - 1)


def correlation(x: list, y: list) -> float:
    n = len(x)
    if n < 2 or max(x) == min(x) or max(y) == min(y):
        return None
    mx = sum(x) / n
    my = sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy)


def corr_after_affine(rho: float, a: float, c: float) -> float:
    if a == 0 or c == 0:
        return None
    return rho if (a > 0) == (c > 0) else 0.0 - rho


def cov_after_affine(cov: float, a: float, c: float) -> float:
    return a * c * cov
