"""Independent oracle for trailing-zeros.

- n <= 3000: compute n! exactly and count how many times the base divides it;
- larger n: Legendre's digit-sum form of the exponent of a prime p in n!, e_p = (n - s_p(n)) / (p - 1), where s_p
  is the sum of the base-p digits of n (the reference sums floor(n / p^k)); the base is factored by trial
  division and the binding prime is the one with the smallest e_p // multiplicity.
"""
import math


def _digit_sum(n, p):
    s = 0
    while n:
        s += n % p
        n //= p
    return s


def _factor(b):
    out, p = {}, 2
    while p * p <= b:
        while b % p == 0:
            out[p] = out.get(p, 0) + 1
            b //= p
        p += 1 if p == 2 else 2
    if b > 1:
        out[b] = out.get(b, 0) + 1
    return out


def trailing_zeros_base(n, base):
    if n <= 3000:
        f, k = math.factorial(n), 0
        while f % base == 0:
            f //= base
            k += 1
        return k
    return min(((n - _digit_sum(n, p)) // (p - 1)) // e for p, e in _factor(base).items())


def trailing_zeros(n):
    return trailing_zeros_base(n, 10)
