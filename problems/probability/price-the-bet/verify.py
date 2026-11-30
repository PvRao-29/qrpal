"""Independent oracle for price-the-bet.

- fair_price: the binomial tail through the order-statistic identity
      P(X >= k) = n! / ((k-1)! (n-k)!) * integral_0^p t^(k-1) (1 - t)^(n-k) dt,
  with (1 - t)^(n-k) expanded and every monomial integrated exactly in fractions (p is an exact binary fraction),
  instead of adding binomial terms;
- normal_approx_price: the upper normal tail by Simpson integration of the density over [z, z + 40], not erfc.
"""
import math
from fractions import Fraction as F


def _tail(n, k, p):
    if k <= 0:
        return F(1)
    if k > n:
        return F(0)
    p = F(p)
    c = F(math.factorial(n), math.factorial(k - 1) * math.factorial(n - k))
    pw = p ** k
    integral = F(0)
    for j in range(n - k + 1):          # integral of t^(k-1) (-t)^j C(n-k, j) from 0 to p
        integral += (-1) ** j * math.comb(n - k, j) * pw / (k + j)
        pw *= p
    return c * integral


def fair_price(n, k, payout, p):
    return float(F(payout) * _tail(n, k, p))


def _upper(z, steps=40000):
    a, b = z, z + 40.0
    h = (b - a) / steps
    f = lambda x: math.exp(-x * x / 2) / math.sqrt(2 * math.pi)
    s = f(a) + f(b) + 4 * math.fsum(f(a + (2 * i - 1) * h) for i in range(1, steps // 2 + 1)) \
        + 2 * math.fsum(f(a + 2 * i * h) for i in range(1, steps // 2))
    return s * h / 3


def normal_approx_price(n, k, payout, p):
    z = (k - 0.5 - n * p) / math.sqrt(n * p * (1 - p))
    tail = _upper(z) if z >= 0 else 1 - _upper(-z)
    return payout * tail
