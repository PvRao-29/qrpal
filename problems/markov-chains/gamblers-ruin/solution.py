"""Gambler's ruin on 0..n with up-probability p (q = 1 - p, r = q / p).

Win probability. w_i = p w_{i+1} + q w_{i-1} with w_0 = 0, w_n = 1. The increments d_i = w_{i+1} - w_i obey
d_i = r d_{i-1}, so they form a geometric sequence and

    w_i = (1 + r + ... + r^(i-1)) / (1 + r + ... + r^(n-1)) = (1 - r^i) / (1 - r^n),     w_i = i / n when r = 1.

Duration. D_i = 1 + p D_{i+1} + q D_{i-1} with D_0 = D_n = 0. Optional stopping on S_t - (p - q) t gives

    D_i = (n w_i - i) / (p - q)      (p != 1/2),          D_i = i (n - i)      (p = 1/2).

Numerics. Near p = 1/2 both closed forms are 0/0 in disguise. Write x = ln r (through log1p, so x keeps its
digits when r is close to 1) and use expm1 for 1 - r^k. The duration numerator

    i (r^n - 1) - n (r^i - 1) = sum_{k >= 2} x^k (i n^k - n i^k) / k!

has no k = 0, 1 terms; when |n x| is small it is summed directly, which avoids the cancellation. For p < 1/2
everything is written in powers of 1 / r so nothing overflows.

Time O(1) (a short series when |n x| < 1/2), space O(1).
"""
import math


def win_prob(i: int, n: int, p: float) -> float:
    if i <= 0:
        return 0.0
    if i >= n:
        return 1.0
    if p <= 0.0:
        return 0.0
    if p >= 1.0:
        return 1.0
    if p == 0.5:
        return i / n
    if p > 0.5:
        x = math.log1p((1.0 - 2.0 * p) / p)             # ln(q / p) < 0
        return math.expm1(i * x) / math.expm1(n * x)
    y = math.log1p((2.0 * p - 1.0) / (1.0 - p))         # ln(p / q) < 0
    return math.exp((n - i) * y) * math.expm1(i * y) / math.expm1(n * y)


def expected_duration(i: int, n: int, p: float) -> float:
    if i <= 0 or i >= n:
        return 0.0
    if p <= 0.0:
        return float(i)
    if p >= 1.0:
        return float(n - i)
    if p == 0.5:
        return float(i * (n - i))
    if p < 0.5:                                          # mirror the walk so that the drift is upward
        i, p = n - i, 1.0 - p
    x = math.log1p((1.0 - 2.0 * p) / p)                  # ln(q / p) < 0
    drift = 2.0 * p - 1.0                                # p - q > 0
    if abs(n * x) >= 0.5:
        return (n * win_prob(i, n, p) - i) / drift
    # i (r^n - 1) - n (r^i - 1) as a power series in x; the k = 0 and k = 1 terms cancel exactly
    total, term_n, term_i = 0.0, float(i), float(n)      # term_n = i (n x)^k / k!,  term_i = n (i x)^k / k!
    for k in range(1, 60):
        term_n *= n * x / k
        term_i *= i * x / k
        if k >= 2:
            total += term_n - term_i
            if abs(term_n) < 1e-18 * abs(total):
                break
    return -total / math.expm1(n * x) / drift
