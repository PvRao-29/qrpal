"""Compounding, and why log returns exist.

Compounding m times a year at a quoted rate `apr` multiplies wealth by (1 + apr / m)^m, so the effective annual
rate is (1 + apr / m)^m - 1. As m -> infinity, (1 + apr / m)^m -> e^apr, giving e^apr - 1.

Under continuous compounding wealth is e^(rate * t); it doubles when rate * t = ln 2.

Log return: ln(1 + simple). Growth factors multiply, so their logs add; simple returns do not add.
Compounded total: prod(1 + r_i) - 1.
Up x then down x: (1 + x)(1 - x) - 1 = -x^2, always a loss.

expm1 / log1p keep full precision for small rates (1 + tiny loses digits). Time O(len(returns)), space O(1).
"""
import math


def effective_rate(apr: float, m: int) -> float:
    return math.expm1(m * math.log1p(apr / m))


def continuous_rate(apr: float) -> float:
    return math.expm1(apr)


def doubling_time(rate: float) -> float:
    if rate <= 0:
        return None
    return math.log(2) / rate


def log_return(simple: float) -> float:
    return math.log1p(simple)


def total_simple_return(returns: list) -> float:
    growth = 1.0
    for r in returns:
        growth *= 1 + r
    return growth - 1


def up_then_down(x: float) -> float:
    return -x * x
