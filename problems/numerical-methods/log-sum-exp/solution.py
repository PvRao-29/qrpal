"""Log-sum-exp, softmax and subtraction in log space.

logsumexp: with m = max(x), sum e^{x_i} = e^m sum e^{x_i - m}. Every shifted term is <= 1 and the largest is exactly
1, so the sum lies in [1, n]: no overflow, and the log of it is safe. Terms that underflow after the shift are below
e^{-745} relative to the sum and cannot change it. Answer: m + log(sum e^{x_i - m}).

softmax: e^{x_i - m} / s with the same shift. Dividing by s (rather than computing exp(x_i - logsumexp)) keeps every
probability accurate to a few ulps even when |x| is large, because x_i - m is computed exactly.

log_sub_exp: ln(e^a - e^b) = a + ln(1 - e^d) with d = b - a < 0. For d close to 0, 1 - e^d cancels: use
-expm1(d). For d very negative, 1 - e^d rounds to 1: use log1p(-e^d). The switch at d = -ln 2 is where both are
accurate (Maechler's log1mexp).

Time O(n), space O(n) for the softmax and O(1) otherwise.
"""
import math


def logsumexp(xs: list) -> float:
    if not xs:
        return None
    m = max(xs)
    return m + math.log(sum(math.exp(x - m) for x in xs))


def softmax(xs: list) -> list:
    if not xs:
        return []
    m = max(xs)
    e = [math.exp(x - m) for x in xs]
    s = sum(e)
    return [v / s for v in e]


def log_sub_exp(a: float, b: float) -> float:
    if a <= b:
        return None
    d = b - a
    if d > -math.log(2.0):
        return a + math.log(-math.expm1(d))
    return a + math.log1p(-math.exp(d))
