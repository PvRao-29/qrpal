"""Independent oracle for taylor, in exact fractions.

- exp_taylor: sum_{k <= n} x^k / k! with explicit powers and factorials (no running term);
- terms_needed: the same exact polynomial against math.exp(x) read as an exact fraction, as the statement says;
- binomial_approx: the k-th derivative of (1 + x)^a at 0 is a (a - 1) ... (a - k + 1), so the polynomial is
  sum_k [a (a - 1) ... (a - k + 1) / k!] x^k, each coefficient computed from scratch.
"""
import math
from fractions import Fraction as F


def _T(x, n):
    x = F(x)
    return sum(x ** k / math.factorial(k) for k in range(n + 1))


def exp_taylor(x, n):
    return float(_T(x, n))


def terms_needed(x, eps):
    target, e = F(math.exp(x)), F(eps)
    n = 0
    while abs(target - _T(x, n)) >= e:
        n += 1
    return n


def binomial_approx(a, x, order):
    a, x = F(a), F(x)
    total = F(0)
    for k in range(order + 1):
        deriv = F(1)
        for j in range(k):
            deriv *= a - j
        total += deriv / math.factorial(k) * x ** k
    return float(total)
