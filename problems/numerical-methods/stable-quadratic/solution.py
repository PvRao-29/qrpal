"""Roots of a x^2 + b x + c that keep their digits.

Cancellation. In (-b +- sqrt(b^2 - 4ac)) / 2a, one sign subtracts two nearly equal numbers whenever b^2 >> |4ac|,
and that root loses about log10(b^2 / |ac|) digits. Compute only the safe one,
    q = -(b/2 + sign(b) sqrt(D)),   D = (b/2)^2 - a c,
and get the roots as q / a and c / q (Vieta: the product of the roots is c / a).

Overflow. (b/2)^2 overflows for |b| > 1.3e154 even when the roots are ordinary. Factor out the larger of (b/2)^2
and |a c| before taking the square root:
    if |b/2| >= sqrt|a| sqrt|c|:  E = 1 - (a (c / h)) / h,  sqrt(D) = |h| sqrt(E)          (h = b/2)
    else:                         E = h (h / c) - a,       D = c E,  sqrt(D) = sqrt|c E|
Under the stated bounds every intermediate stays finite (|a (c/h)| <= |h| in the first branch, h^2/|c| < |a| in
the second), and an underflow in a term only happens when that term is negligible.

Degenerate cases: a = 0 gives the linear root -c/b (None if b = 0 too); c = 0 gives the roots 0 and -b/a.

Time and space O(1).
"""
import math


def quadratic_roots(a: float, b: float, c: float):
    if a == 0:
        return None if b == 0 else [-c / b]
    if c == 0:
        return sorted([0.0, -b / a])
    h = b / 2
    if abs(h) >= math.sqrt(abs(a)) * math.sqrt(abs(c)):
        e = 1.0 - (a * (c / h)) / h
        if e < 0:
            return []
        root_d = abs(h) * math.sqrt(e)
    else:
        e = h * (h / c) - a
        if (e < 0) != (c < 0) and e != 0:       # D = c * e < 0
            return []
        root_d = math.sqrt(abs(c * e))            # |c e| <= 2 |a c|: no overflow
    q = -(h + math.copysign(root_d, h))
    if q == 0:                                   # h = 0 and D = 0 means c = 0, handled above
        return []
    return sorted([q / a, c / q])
