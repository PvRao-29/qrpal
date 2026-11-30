"""Taylor polynomials.

e^x has every derivative equal to e^x, so at 0 every derivative is 1 and

    T_n(x) = sum_{k=0..n} x^k / k!.

Build each term from the previous one (multiply by x / k) instead of computing powers and factorials separately.

terms_needed: keep adding terms until |e^x - T_n(x)| < eps and report the first n where that happens.

Binomial series: f(x) = (1 + x)^a has f^(k)(0) = a (a - 1) ... (a - k + 1), so

    (1 + x)^a ~ sum_{k=0..order} [a (a - 1) ... (a - k + 1) / k!] x^k,

and again each term is the previous one times (a - k + 1) x / k. Nothing requires a to be an integer.

Time O(n) (or O(order)), space O(1).
"""
import math


def exp_taylor(x: float, n: int) -> float:
    term, total = 1.0, 1.0
    for k in range(1, n + 1):
        term *= x / k
        total += term
    return total


def terms_needed(x: float, eps: float) -> int:
    target = math.exp(x)
    term, total, n = 1.0, 1.0, 0
    while abs(target - total) >= eps:
        n += 1
        term *= x / n
        total += term
    return n


def binomial_approx(a: float, x: float, order: int) -> float:
    term, total = 1.0, 1.0
    for k in range(1, order + 1):
        term *= (a - k + 1) * x / k
        total += term
    return total
