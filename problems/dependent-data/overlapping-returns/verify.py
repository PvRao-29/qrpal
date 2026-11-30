"""Independent oracle for overlapping returns.

Part 1 never uses the trapezoid of day counts that solution.py sums:
- T <= 300: brute force over every pair of windows, Var(sum R) = sigma^2 sum_{a,b} |W_a n W_b|, with the overlap
  of two windows counted as an intersection of index sets;
- larger T: by lags, sum_{|j| < min(m, h)} (m - |j|)(h - |j|), an exact integer sum (h or m is at most 10^6).
Follow-up: the Hansen-Hodrick variance written as a quadratic form, S / m = u' W u / m^2 with W_ab = 1 when
|a - b| < h, summed pair by pair in exact fractions (every float is an exact binary fraction) when m <= 400, and
as a band sum with math.fsum otherwise. The windows are summed from scratch in fractions.
check(): factor 1 when h = 1 or h = T, factor symmetric under m <-> h, and close to h for long samples."""
import math
from fractions import Fraction


def _sum_c2(T, h):
    m = T - h + 1
    if T <= 300:
        wins = [set(range(t, t + h)) for t in range(m)]
        return sum(len(a & b) for a in wins for b in wins)
    a = min(m, h)
    return sum((m - abs(j)) * (h - abs(j)) for j in range(-a + 1, a))


def overlap_sum_variance(T, h, sigma):
    if h > T:
        return None
    return float(Fraction(sigma) ** 2 * _sum_c2(T, h))


def overlap_variance_factor(T, h):
    if h > T:
        return None
    m = T - h + 1
    return float(Fraction(_sum_c2(T, h), m * h))


def hansen_hodrick_se(r, h):
    T = len(r)
    if h > T:
        return None
    m = T - h + 1
    if m <= 400:
        F = [Fraction(x) for x in r]
        R = [sum(F[t:t + h], Fraction(0)) for t in range(m)]
        mean = sum(R, Fraction(0)) / m
        u = [x - mean for x in R]
        q = sum(u[a] * u[b] for a in range(m) for b in range(m) if abs(a - b) < h)
        S = q / m
        if S <= 0:
            return None
        return math.sqrt(float(S / m))
    R = [math.fsum(r[t:t + h]) for t in range(m)]
    mean = math.fsum(R) / m
    u = [x - mean for x in R]
    q = math.fsum(u[a] * u[b] for a in range(m) for b in range(max(0, a - h + 1), min(m, a + h)))
    return None if q <= 0 else math.sqrt(q / m / m)


def check(ref):
    fails = []
    for T in (1, 5, 17, 400, 10 ** 7):
        if ref["overlap_variance_factor"](T, 1) != 1.0 or ref["overlap_variance_factor"](T, T) != 1.0:
            fails.append(f"h = 1 and h = T must give factor 1 (T = {T})")
    for m, h in ((3, 7), (10, 4), (1000, 30)):
        T1, T2 = m + h - 1, h + m - 1
        a = ref["overlap_sum_variance"](T1, h, 1.0)
        b = ref["overlap_sum_variance"](T2, m, 1.0)
        if not math.isclose(a, b, rel_tol=1e-12):
            fails.append(f"Var(sum) should be symmetric in m and h: m={m}, h={h}")
    f = ref["overlap_variance_factor"](10 ** 9, 12)
    if not math.isclose(f, 12, rel_tol=1e-6):
        fails.append(f"factor for a long sample should be about h: {f}")
    return fails
