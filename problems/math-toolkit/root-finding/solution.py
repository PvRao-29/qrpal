"""Root finding: Newton and bisection.

Newton: replace f by its tangent line at x and solve that instead: x_new = x - f(x) / f'(x). Horner's rule gives
f and f' in one pass over the coefficients (highest degree first):

    d = d * x + f;   f = f * x + c        for each coefficient c.

Bisection: keep a bracket [lo, hi] on which f changes sign. Evaluate the midpoint and keep the half that still
has the sign change. The bracket halves every step, so after k steps the root is pinned to (hi - lo) / 2^k.

Square root: Newton on f(x) = x^2 - a gives x_new = (x + a / x) / 2, the Babylonian rule.

Time O(steps * degree) for Newton, O(degree * log((hi - lo) / tol)) for bisection, space O(1).
"""


def _f_and_slope(coeffs, x):
    f, d = 0.0, 0.0
    for c in coeffs:
        d = d * x + f
        f = f * x + c
    return f, d


def newton_steps(coeffs: list, x0: float, steps: int) -> float:
    x = float(x0)
    for _ in range(steps):
        f, d = _f_and_slope(coeffs, x)
        if d == 0:
            return None
        x -= f / d
    return x


def bisect(coeffs: list, lo: float, hi: float, tol: float) -> float:
    f_lo = _f_and_slope(coeffs, lo)[0]
    f_hi = _f_and_slope(coeffs, hi)[0]
    if (f_lo > 0) == (f_hi > 0):
        return None
    while hi - lo > tol:
        mid = (lo + hi) / 2
        f_mid = _f_and_slope(coeffs, mid)[0]
        if f_mid == 0:
            return mid
        if (f_mid > 0) == (f_lo > 0):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def newton_sqrt(a: float, steps: int) -> float:
    x = float(a)
    for _ in range(steps):
        x = (x + a / x) / 2
    return x
