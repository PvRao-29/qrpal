"""Golden-section search, how many steps it needs, and why a minimiser should come from f' = 0.

Bracket [a, b] with interior points c = b - g (b - a) and d = a + g (b - a), g = (sqrt 5 - 1) / 2. If f(c) < f(d)
the minimum of a unimodal f is in [a, d], otherwise in [c, b]. Because g^2 = 1 - g, the surviving interior point
is exactly one of the two interior points of the new bracket, so each step costs one new evaluation and shrinks
the width by g = 0.618.

Iterations to reach width tol: the smallest n with width * g^n <= tol, i.e. n = ceil(log(tol / width) / log g),
corrected by one step either way where the logs round across an integer.

Precision. Near a minimum f(x) = f(x*) + f''(x*) (x - x*)^2 / 2, so f(x) and f(x*) are indistinguishable in
floating point once |x - x*| < sqrt(2 u |f(x*)| / f''): any method that compares f values cannot locate x* better
than about sqrt(u) ~ 1e-8 relative. f'(x) is linear in x - x*, so a root of f' can be found to u. The reference
bisects f' (Horner on the derivative's coefficients) until the bracket stops shrinking.

Time O(n * degree); space O(degree).
"""
import math

_G = (math.sqrt(5.0) - 1.0) / 2.0


def _poly(coeffs):
    def f(x):
        v = 0.0
        for c in coeffs:
            v = v * x + c
        return v
    return f


def golden_bracket(coeffs: list, a: float, b: float, n: int) -> list:
    f = _poly(coeffs)
    for _ in range(n):
        c = b - _G * (b - a)
        d = a + _G * (b - a)
        if f(c) < f(d):
            b = d
        else:
            a = c
    return [a, b]


def golden_iterations(width: float, tol: float) -> int:
    if width <= tol:
        return 0
    n = max(0, math.ceil(math.log(tol / width) / math.log(_G)))
    while n > 0 and width * _G ** (n - 1) <= tol:
        n -= 1
    while width * _G ** n > tol:
        n += 1
    return n


def precise_minimiser(coeffs: list, a: float, b: float) -> float:
    deg = len(coeffs) - 1
    fp = _poly([c * (deg - i) for i, c in enumerate(coeffs[:-1])])
    lo, hi = a, b                              # f' < 0 at lo, > 0 at hi for an interior minimum
    while True:
        mid = (lo + hi) / 2
        if mid <= lo or mid >= hi:
            return mid
        v = fp(mid)
        if v == 0:
            return mid
        if v < 0:
            lo = mid
        else:
            hi = mid
