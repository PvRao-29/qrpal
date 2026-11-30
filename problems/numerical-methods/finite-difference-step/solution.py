"""Optimal finite-difference steps, and a central difference that uses one.

Forward: E(h) = M h / 2 + 2 eps F / h. E'(h) = M/2 - 2 eps F / h^2 = 0 gives h* = 2 sqrt(eps F / M); at h* the two
terms are equal, so E* = 2 * (M h*/2) = 2 sqrt(eps F M).

Central: E(h) = M h^2 / 6 + eps F / h. E'(h) = M h / 3 - eps F / h^2 = 0 gives h*^3 = 3 eps F / M, so
h* = (3 eps F / M)^(1/3). At h* the truncation term is half the rounding term (M h*^2 / 6 = eps F / (2 h*)), so
E* = (3/2) eps F / h* = (3/2) 3^(-1/3) eps^(2/3) F^(2/3) M^(1/3).
Each root is taken factor by factor, because eps F / M can overflow or underflow when h* and E* do not.

The derivative: h from the central formula with eps = 2^-53 and F = |f(x)|, then evaluate at x + h and x - h and
divide by the step actually taken, (x + h) - (x - h), which differs from 2h by the rounding of x + h (that error
is u |x| / h relative, 1e-9 for x = 1000).

Time and space O(1).
"""
import math

_U = 2.0 ** -53


def fd_step(method: str, f_abs: float, deriv_abs: float, eps: float) -> list:
    F, M = f_abs, deriv_abs
    # each factor gets its own root: eps * F / M can underflow or overflow even when h* and E* are ordinary
    if method == "forward":
        se, sf, sm = math.sqrt(eps), math.sqrt(F), math.sqrt(M)
        return [2.0 * se * (sf / sm), 2.0 * se * sf * sm]
    ce, cf, cm = eps ** (1 / 3), F ** (1 / 3), M ** (1 / 3)
    c3 = 3.0 ** (1 / 3)
    return [c3 * ce * (cf / cm), 1.5 / c3 * ce * ce * (cf * cf) * cm]


def central_derivative(name: str, x: float, d3: float) -> float:
    f = getattr(math, name)
    h = fd_step("central", abs(f(x)), d3, _U)[0]
    xp, xm = x + h, x - h
    return (f(xp) - f(xm)) / (xp - xm)
