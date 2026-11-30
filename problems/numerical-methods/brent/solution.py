"""Brent's method: bisection's guarantee with the speed of interpolation.

Inverse quadratic interpolation: fit x as a quadratic function of y through (fa, a), (fb, b), (fc, c) and read off
x at y = 0 (Lagrange form):
    x = a fb fc / ((fa - fb)(fa - fc)) + b fa fc / ((fb - fa)(fb - fc)) + c fa fb / ((fc - fa)(fc - fb)).
Interpolating x(y) rather than y(x) avoids solving a quadratic and always gives one real candidate.

Brent (zeroin): keep a bracket [b, c] with f(b) f(c) < 0 and |f(b)| <= |f(c)|, b the best estimate. Each step
tries inverse quadratic interpolation (or the secant if only two distinct points are available), and accepts the
step only if it stays well inside the bracket and shrinks fast enough (|p/q| less than half the step before last);
otherwise it bisects. So the bracket is never lost, the method never takes many more evaluations than bisection,
and near a simple root it converges superlinearly (order about 1.84).

The reference runs to full precision (tolerance 2 eps |b| plus 1e-300) so that its root is the true root; the
problem accepts anything within the caller's tol of it.

IRR: with x = 1 / (1 + r), NPV(r) = sum cf_t x^t is a polynomial in x. One sign change in the cash flows means
exactly one positive root (Descartes' rule of signs). Bracket it in x by doubling from [0, 1], solve with Brent,
return r = 1/x - 1.

Time: O(degree) per evaluation, O(log((hi - lo)/tol)) evaluations at worst, far fewer when f is smooth.
"""
import math

_EPS = 2.0 ** -52


def iqi_step(a: float, fa: float, b: float, fb: float, c: float, fc: float) -> float:
    if fa == fb or fa == fc or fb == fc:
        return None
    return (a * fb * fc / ((fa - fb) * (fa - fc)) + b * fa * fc / ((fb - fa) * (fb - fc))
            + c * fa * fb / ((fc - fa) * (fc - fb)))


def _brent(f, a, b, tol):
    fa, fb = f(a), f(b)
    if fa == 0:
        return a
    if fb == 0:
        return b
    if (fa > 0) == (fb > 0):
        return None
    c, fc = a, fa
    d = e = b - a
    for _ in range(1000):
        if (fb > 0) == (fc > 0):
            c, fc = a, fa
            d = e = b - a
        if abs(fc) < abs(fb):
            a, b, c = b, c, b
            fa, fb, fc = fb, fc, fb
        tol1 = 2.0 * _EPS * abs(b) + 0.5 * tol
        xm = 0.5 * (c - b)
        if abs(xm) <= tol1 or fb == 0:
            return b
        if abs(e) >= tol1 and abs(fa) > abs(fb):
            s = fb / fa
            if a == c:                           # secant
                p, q = 2.0 * xm * s, 1.0 - s
            else:                                # inverse quadratic interpolation
                q, r = fa / fc, fb / fc
                p = s * (2.0 * xm * q * (q - r) - (b - a) * (r - 1.0))
                q = (q - 1.0) * (r - 1.0) * (s - 1.0)
            if p > 0:
                q = -q
            p = abs(p)
            if 2.0 * p < min(3.0 * xm * q - abs(tol1 * q), abs(e * q)):
                e, d = d, p / q
            else:
                d = e = xm
        else:
            d = e = xm
        a, fa = b, fb
        b += d if abs(d) > tol1 else math.copysign(tol1, xm)
        fb = f(b)
    return b


def _poly(coeffs):
    def f(x):
        v = 0.0
        for c in coeffs:
            v = v * x + c
        return v
    return f


def brent_root(coeffs: list, lo: float, hi: float, tol: float) -> float:
    return _brent(_poly(coeffs), float(lo), float(hi), 1e-300)


def irr(cashflows: list) -> float:
    if all(c >= 0 for c in cashflows) or all(c <= 0 for c in cashflows):
        return None
    k = next(i for i, c in enumerate(cashflows) if c != 0)
    f = _poly(cashflows[k:][::-1])                   # sum cf_t x^(t-k): leading zero flows only add a root at 0
    hi = 1.0
    while (f(hi) > 0) == (f(0.0) > 0) and f(hi) != 0:
        hi *= 2.0
    x = _brent(f, 0.0, hi, 1e-300)
    return 1.0 / x - 1.0
