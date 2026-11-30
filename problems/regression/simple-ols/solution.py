"""The two regression lines.

Setting the derivatives of sum (y_i - a - b x_i)^2 to zero gives

    a = ybar - b * xbar,     b = Sxy / Sxx = Cov(x, y) / Var(x) = rho * s_y / s_x

with Sxy = sum (x_i - xbar)(y_i - ybar), Sxx = sum (x_i - xbar)^2, Syy likewise. The explained sum of squares
is b^2 * Sxx = Sxy^2 / Sxx, so R^2 = Sxy^2 / (Sxx * Syy) = rho^2.

Regressing x on y instead gives slope Sxy / Syy. The product of the two slopes is Sxy^2 / (Sxx * Syy) = R^2,
so the reverse slope is R^2 / slope_yx (and 0 when slope_yx = 0, because then Sxy = 0).

Time O(n), space O(1).
"""


def simple_ols(x: list, y: list) -> list:
    if max(x) == min(x):
        return None
    n = len(x)
    mx = sum(x) / n
    my = sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    slope = sxy / sxx
    intercept = my - slope * mx
    if max(y) == min(y):
        return [my, 0.0, 0.0]
    syy = sum((b - my) ** 2 for b in y)
    return [intercept, slope, sxy * sxy / (sxx * syy)]


def reverse_slope(slope_yx: float, r_squared: float) -> float:
    if slope_yx == 0:
        return 0.0
    return r_squared / slope_yx


def slope_from_stats(rho: float, sd_x: float, sd_y: float) -> float:
    return rho * sd_y / sd_x
