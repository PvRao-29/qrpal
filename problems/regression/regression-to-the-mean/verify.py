"""Independent oracle for Regression to the Mean.

- predict: minimise E[(Y - a - bX)^2] through the population normal equations
      [1, mx; mx, sx^2 + mx^2] [a; b] = [my; rho sx sy + mx my],
  solved by Cramer's rule in exact fractions; expected_z is the same with standard units;
- prob_y_above_mean: in standard units, integrate the bivariate normal density f(z, y) over y > 0 with Simpson's
  rule (split where the integrand peaks, range out to 14 conditional sds) and divide by the standard normal
  density at z. No conditional-distribution formula and no erf. For |rho| = 1 the statement's convention is
  applied as written.
"""
import math
from fractions import Fraction as F


def predict(mx, sx, my, sy, rho, x):
    mx, sx, my, sy, rho, x = (F(v) for v in (mx, sx, my, sy, rho, x))
    det = (sx * sx + mx * mx) - mx * mx
    rhs1, rhs2 = my, rho * sx * sy + mx * my
    a = (rhs1 * (sx * sx + mx * mx) - mx * rhs2) / det
    b = (rhs2 - mx * rhs1) / det
    return float(a + b * x)


def expected_z(rho, z):
    return predict(0, 1, 0, 1, rho, z)


def _simpson(f, a, b, steps=20000):
    if b <= a:
        return 0.0
    h = (b - a) / steps
    s = f(a) + f(b) + 4 * math.fsum(f(a + (2 * i - 1) * h) for i in range(1, steps // 2 + 1)) \
        + 2 * math.fsum(f(a + 2 * i * h) for i in range(1, steps // 2))
    return s * h / 3


def prob_y_above_mean(rho, z):
    if abs(rho) >= 1:
        m = rho * z
        return None if m == 0 else (1.0 if m > 0 else 0.0)
    k = 1 - rho * rho
    joint = lambda y: math.exp(-(z * z - 2 * rho * z * y + y * y) / (2 * k)) / (2 * math.pi * math.sqrt(k))
    marg = math.exp(-z * z / 2) / math.sqrt(2 * math.pi)
    c, w = rho * z, math.sqrt(k)                    # where the integrand peaks, and its width
    lo, hi = 0.0, max(c, 0.0) + 14 * w
    if lo < c < hi:
        mass = _simpson(joint, lo, c) + _simpson(joint, c, hi)
    else:
        mass = _simpson(joint, lo, hi)
    return mass / marg
