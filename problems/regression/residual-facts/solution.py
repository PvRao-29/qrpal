"""Residuals of a least-squares line, with and without an intercept.

With an intercept, minimise Q(a, b) = sum (y_i - a - b x_i)^2:

    dQ/da = -2 sum e_i     = 0      residuals sum to zero
    dQ/db = -2 sum x_i e_i = 0      residuals are orthogonal to x

These two normal equations give b = Sxy / Sxx and a = ybar - b xbar.

Without an intercept there is only one coefficient and so only one condition, sum x_i e_i = 0, which gives
b = sum x_i y_i / sum x_i^2. Nothing forces sum e_i = 0 any more: it equals n (ybar - b xbar).

Time O(n), space O(n) for the residual list.
"""


def residuals(x: list, y: list) -> list:
    if max(x) == min(x):
        return None
    n = len(x)
    mx = sum(x) / n
    my = sum(y) / n
    b = sum((u - mx) * (v - my) for u, v in zip(x, y)) / sum((u - mx) ** 2 for u in x)
    a = my - b * mx
    return [v - a - b * u for u, v in zip(x, y)]


def slope_through_origin(x: list, y: list) -> float:
    sxx = sum(u * u for u in x)
    if sxx == 0:
        return None
    return sum(u * v for u, v in zip(x, y)) / sxx


def residual_checks(x: list, y: list) -> list:
    b = slope_through_origin(x, y)
    if b is None:
        return None
    e = [v - b * u for u, v in zip(x, y)]
    return [sum(e), sum(u * r for u, r in zip(x, e))]
