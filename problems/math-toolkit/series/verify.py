"""Independent oracle for series: add up the terms, no closed forms.

Finite sums are summed term by term in exact fractions; infinite sums term by term in 50-digit decimals until the
terms fall below 1e-45 of the running total (divergence, |r| >= 1 or rate <= 0, is decided by the definition).
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def geometric_sum(a, r, n):
    a, r = F(a), F(r)
    return float(sum(a * r ** k for k in range(n)))


def _infinite(term):
    with localcontext() as c:
        c.prec = 50
        total, k = D(0), 0
        while True:
            t = term(k)
            total += t
            if k > 10 and abs(t) <= D("1e-45") * max(abs(total), D(1)):
                return float(total)
            k += 1


def geometric_total(a, r):
    if abs(r) >= 1:
        return None
    A, R = D(repr(float(a))), D(repr(float(r)))
    return _infinite(lambda k: A * R ** k)


def weighted_geometric(r):
    if abs(r) >= 1:
        return None
    R = D(repr(float(r)))
    return _infinite(lambda k: (k + 1) * R ** (k + 1))


def annuity_pv(payment, rate, n):
    pay, v = F(payment), 1 / (1 + F(rate))
    return float(sum(pay * v ** k for k in range(1, n + 1)))


def perpetuity_pv(payment, rate):
    if rate <= 0:
        return None
    P, V = D(repr(float(payment))), 1 / (1 + D(repr(float(rate))))
    return _infinite(lambda k: P * V ** (k + 1))
