"""Compensated and pairwise summation.

Kahan: after t = s + y, the rounding error of that addition is exactly (s + y) - t, and when |s| >= |y| the
expression (t - s) - y computes minus that error exactly (t - s is exact by Sterbenz, and subtracting y leaves the
low part that was lost). Keeping it in c and subtracting it from the next term feeds the lost bits back in.
Error <= (2u + O(n u^2)) sum |x_i|: independent of n to first order.

Neumaier: the same idea without assuming |s| >= |x|: the exact error of t = s + x is (s - t) + x if |s| >= |x| and
(x - t) + s otherwise (Fast2Sum on the larger operand). The errors are accumulated separately and added at the end,
so a huge term that later cancels does not wipe out the small ones.

Pairwise: a balanced binary tree of additions. Each term takes part in about log2 n roundings instead of up to n,
so the error bound is O(u log2 n) sum |x_i|.

summation_errors: the exact sum via math.fsum's exactness is not enough (fsum rounds the sum), so use exact
fractions: error = float(Fraction(computed) - sum of Fraction(x_i)).

Time O(n) each (pairwise O(n) additions, O(log n) recursion depth; the slicing here costs O(n log n) copying).
Space O(1), O(n) for the pairwise slices.
"""
from fractions import Fraction


def kahan_sum(xs: list) -> float:
    s, c = 0.0, 0.0
    for x in xs:
        y = x - c
        t = s + y
        c = (t - s) - y
        s = t
    return s


def _pairwise(xs, lo, hi):
    n = hi - lo
    if n == 0:
        return 0.0
    if n == 1:
        return float(xs[lo])
    mid = lo + n // 2
    return _pairwise(xs, lo, mid) + _pairwise(xs, mid, hi)


def pairwise_sum(xs: list) -> float:
    return _pairwise(xs, 0, len(xs))


def neumaier_sum(xs: list) -> float:
    s, c = 0.0, 0.0
    for x in xs:
        t = s + x
        if abs(s) >= abs(x):
            c += (s - t) + x
        else:
            c += (x - t) + s
        s = t
    return s + c


def summation_errors(xs: list) -> list:
    exact = sum((Fraction(x) for x in xs), Fraction(0))
    naive = 0.0
    for x in xs:
        naive += x
    return [float(Fraction(naive) - exact), float(Fraction(kahan_sum(xs)) - exact)]
