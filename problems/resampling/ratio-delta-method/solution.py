"""Delta method for R-hat = mean(x) / mean(y).

First order. g(a, b) = a / b has gradient (1/b, -a/b^2). The vector of means (x-bar, y-bar) has covariance
Sigma / n, Sigma = [[vx, cxy], [cxy, vy]], so
    Var(R-hat) ~ grad' Sigma grad / n = (vx - 2 R cxy + R^2 vy) / (n my^2),   R = mx / my.
The bracket is Var(X - R Y): R-hat - R ~ mean(X - R Y) / my, the average of the "residuals" X - R Y.

Plug-in version. With divide-by-n moments the bracket is exactly (1/n) sum (x_i - R-hat y_i)^2, because
mean(x - R-hat y) = 0. That form needs no subtraction of large numbers, so it survives a big common level.

Second order. g_aa = 0, g_ab = -1/b^2, g_bb = 2a/b^3, so
    E[R-hat] - R ~ (1/2)(2 g_ab cxy + g_bb vy) / n = (R vy - cxy) / (n my^2).

Time O(1) for the formulas, O(n) for the data version; space O(1).
"""
import math


def ratio_se(mx, my, vx, vy, cxy, n):
    if my == 0:
        return None
    r = mx / my
    v = (vx - 2 * r * cxy + r * r * vy) / (n * my * my)
    return math.sqrt(max(v, 0.0))


def ratio_se_from_data(xs, ys):
    n = len(xs)
    if n < 2:
        return None
    sx, sy = math.fsum(xs), math.fsum(ys)
    if sy == 0:
        return None
    r = sx / sy
    ybar = sy / n
    resid = math.fsum((x - r * y) ** 2 for x, y in zip(xs, ys)) / n
    return math.sqrt(resid / n) / abs(ybar)


def ratio_bias(mx, my, vx, vy, cxy, n):
    if my == 0:
        return None
    r = mx / my
    return (r * vy - cxy) / (n * my * my)
