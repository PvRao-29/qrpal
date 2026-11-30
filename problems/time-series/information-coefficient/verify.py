"""Independent oracle for information-coefficient, in exact fractions.

- Pearson by the pairwise identity: covariance and variances are, up to the same constant, sums over all pairs
  i < j of (a_i - a_j)(b_i - b_j), (a_i - a_j)^2 and (b_i - b_j)^2 (no means); the square root at 40 digits;
- average ranks by counting: rank_i = #{j : v_j < v_i} + (#{j : v_j == v_i} + 1) / 2 (no sorting).
Covers series of up to 1500 values.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _pearson(a, b):
    n = len(a)
    if n < 2:
        return None
    A, B = [F(x) for x in a], [F(x) for x in b]
    sab = saa = sbb = F(0)
    for i in range(n):
        for j in range(i + 1, n):
            da, db = A[i] - A[j], B[i] - B[j]
            sab += da * db
            saa += da * da
            sbb += db * db
    if saa == 0 or sbb == 0:
        return None
    r2 = sab * sab / (saa * sbb)
    with localcontext() as c:
        c.prec = 40
        mag = float(D(r2.numerator).sqrt() / D(r2.denominator).sqrt())
    return mag if sab >= 0 else -mag


def _ranks(v):
    return [sum(1 for y in v if y < x) + F(sum(1 for y in v if y == x) + 1, 2) for x in v]


def ic(signal, fwd_returns):
    return _pearson(signal, fwd_returns)


def rank_ic(signal, fwd_returns):
    if len(signal) < 2:
        return None
    return _pearson(_ranks(signal), _ranks(fwd_returns))


def ic_decay(signal, returns, max_lag):
    n = len(signal)
    return [_pearson(signal[:n - lag], returns[lag:]) if lag < n else None for lag in range(1, max_lag + 1)]


def covers(t):
    return len(t["args"][0]) <= 1500
