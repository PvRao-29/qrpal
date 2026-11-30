"""Independent oracle for expectation-by-integration: the definitions, not the closed forms.

- uniform: integrate max(u, c) and |u - c| over [0, 1] exactly, splitting at the kink (the trapezoid rule is exact
  on each linear piece), in fractions;
- exponential: E[min(X, t)] = integral_0^t x lam e^{-lam x} dx + t P(X > t) (the expectation as written, not the
  tail formula), with the integral by composite Simpson on a fine grid;
- staircase: read the distribution off the survival function (an atom of 1 - s_0 at 0, and s_{i-1} - s_i at t_i)
  and take sum t_i p_i, exactly.
"""
import math
from fractions import Fraction as F


def _piecewise(g, c):
    pts = sorted({F(0), F(1)} | ({F(c)} if 0 < c < 1 else set()))
    return sum((b - a) * (g(a) + g(b)) / 2 for a, b in zip(pts, pts[1:]))


def uniform_expected_max(c):
    C = F(c)
    return float(_piecewise(lambda u: max(u, C), c))


def uniform_expected_abs(c):
    C = F(c)
    return float(_piecewise(lambda u: abs(u - C), c))


def exp_expected_min(lam, t):
    if t == 0:
        return 0.0
    steps = 40000
    h = t / steps
    f = lambda x: x * lam * math.exp(-lam * x)
    s = f(0.0) + f(t) + 4 * math.fsum(f((2 * i - 1) * h) for i in range(1, steps // 2 + 1)) \
        + 2 * math.fsum(f(2 * i * h) for i in range(1, steps // 2))
    return s * h / 3 + t * math.exp(-lam * t)


def expected_from_survival(times, survival):
    s = [F(x) for x in survival]
    total = F(0)
    for i in range(1, len(times)):
        total += F(times[i]) * (s[i - 1] - s[i])
    return float(total)
