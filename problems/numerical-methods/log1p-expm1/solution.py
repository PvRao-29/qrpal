"""log1p and expm1 from log and exp, and a compound return that keeps its digits.

log1p. Let u = fl(1 + x). The rounding error of that addition is the whole problem, but u is known exactly, and
u - 1 is computed exactly (Sterbenz), so x' = u - 1 is the number whose log of (1 + x') we can take exactly:
ln(u) = ln(1 + x'). Since ln(1 + t)/t is smooth and close to 1 for small t, ln(1 + x) / x ~= ln(1 + x') / x',
which gives log1p(x) = ln(u) * x / (u - 1). If u == 1 then |x| < eps and ln(1 + x) = x to double precision.
(Goldberg's trick; the relative error is a few ulps.)

expm1. Let u = fl(e^x). If u == 1, |x| < eps/2 and e^x - 1 = x. Otherwise (e^x - 1)/x ~= (u - 1)/ln(u), the same
smooth-ratio argument with t = ln(u): expm1(x) = (u - 1) * x / ln(u). If u - 1 == -1 (x very negative), the answer
is -1 to double precision. (Kahan's trick.)

compound. (1 + r)^n - 1 = e^{n ln(1 + r)} - 1 = expm1(n * log1p(r)): the small quantity n ln(1 + r) is computed
with full relative precision and never added to 1.

Time and space O(1).
"""
import math


def log1p(x: float) -> float:
    u = 1.0 + x
    if u == 1.0:
        return x
    return math.log(u) * x / (u - 1.0)


def expm1(x: float) -> float:
    u = math.exp(x)
    if u == 1.0:
        return x
    um1 = u - 1.0
    if um1 == -1.0:
        return -1.0
    return um1 * x / math.log(u)


def compound(r: float, n: float) -> float:
    return math.expm1(n * math.log1p(r))
