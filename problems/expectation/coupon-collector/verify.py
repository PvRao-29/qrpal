"""Independent oracle for the coupon collector.

- Waiting times by Poissonisation (no stages, no inclusion-exclusion): run the draws as a rate-1 Poisson process;
  then type i arrives as an independent Poisson process of rate p_i, and since each draw takes unit expected time,
      E[T] = integral_0^inf (1 - prod_i (1 - exp(-p_i t))) dt.
  The integrand is written as -expm1(sum_i log1p(-exp(-p_i t))) so that it keeps its digits, and integrated by
  composite Simpson on [0, t_end], with t_end far enough out that the tail is below 1e-18 of the answer.
- Expected distinct faces after `rolls` rolls: iterate E[D_{t+1}] = E[D_t] + (n - E[D_t]) / n (the next roll is new
  with probability (n - D_t) / n, and that is linear in D_t), 50-digit decimals.
"""
import math
from decimal import Decimal as D, localcontext


def _poisson_wait(probs, steps=200000):
    pmin = min(probs)
    t_end = (math.log(len(probs)) + 45) / pmin
    def f(t):
        s = sum(math.log1p(-math.exp(-p * t)) if p * t > 1e-300 else -math.inf for p in probs)
        return 1.0 if s == -math.inf else -math.expm1(s)
    h = t_end / steps
    total = f(0.0) + f(t_end) + 4 * math.fsum(f((2 * i - 1) * h) for i in range(1, steps // 2 + 1)) \
        + 2 * math.fsum(f(2 * i * h) for i in range(1, steps // 2))
    return total * h / 3


def _equal_wait(n, steps=200000):
    t_end = n * (math.log(n) + 45)
    def f(t):
        if t == 0:
            return 1.0
        return -math.expm1(n * math.log1p(-math.exp(-t / n)))
    h = t_end / steps
    total = f(0.0) + f(t_end) + 4 * math.fsum(f((2 * i - 1) * h) for i in range(1, steps // 2 + 1)) \
        + 2 * math.fsum(f(2 * i * h) for i in range(1, steps // 2))
    return total * h / 3


def expected_rolls_all_faces(n):
    return _equal_wait(n)


def expected_draws(probs):
    return _poisson_wait(probs)


def expected_distinct(n, rolls):
    with localcontext() as c:
        c.prec = 50
        e, n_ = D(0), D(n)
        for _ in range(rolls):
            e += (n_ - e) / n_
        return float(e)


TOLERANCE = {"rtol": 1e-9, "atol": 1e-12}
