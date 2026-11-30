"""Overlapping h-period returns and the Hansen-Hodrick standard error.

R_t = r_t + ... + r_{t+h-1}, t = 1..m, m = T - h + 1, from i.i.d. one-period returns with variance sigma^2.

Variance of their sum. sum_t R_t = sum_s c_s r_s, where c_s is the number of windows that contain day s. Going
along the T days, c_s climbs 1, 2, ..., a - 1, stays at a for b - a + 1 days and falls back, with
a = min(m, h), b = max(m, h). Hence
    Var(sum_t R_t) = sigma^2 sum_s c_s^2 = sigma^2 [ (a - 1) a (2a - 1) / 3 + (b - a + 1) a^2 ].
The same number by lags: Cov(R_t, R_{t+j}) = sigma^2 max(h - |j|, 0) and there are m - |j| pairs at lag j.
Treating the m windows as independent would give m h sigma^2, so the variance factor is sum c_s^2 / (m h),
close to h when m >> h: the i.i.d. t-statistic is about sqrt(h) too big.

Hansen-Hodrick. The overlap makes R_t an MA(h - 1): its autocovariances are zero beyond lag h - 1, so the long-run
variance is g_0 + 2 sum_{j=1}^{h-1} g_j, estimated with sample autocovariances (divisor m, demeaned) and flat
weights; se(Rbar) = sqrt(S / m). Flat weights do not guarantee S >= 0 (Newey-West's tapering does); a negative
estimate is reported as None.

Time O(1) for Part 1, O(T h) for the follow-up. Space O(T).
"""
import math


def _sum_c2(T, h):
    m = T - h + 1
    a, b = min(m, h), max(m, h)
    return (a - 1) * a * (2 * a - 1) // 3 + (b - a + 1) * a * a


def overlap_sum_variance(T, h, sigma):
    if h > T:
        return None
    return sigma * sigma * _sum_c2(T, h)


def overlap_variance_factor(T, h):
    if h > T:
        return None
    m = T - h + 1
    return _sum_c2(T, h) / (m * h)


def hansen_hodrick_se(r, h):
    T = len(r)
    if h > T:
        return None
    m = T - h + 1
    R = [math.fsum(r[t:t + h]) for t in range(m)]
    mean = math.fsum(R) / m
    u = [x - mean for x in R]
    S = math.fsum(x * x for x in u) / m
    for j in range(1, min(h, m)):
        S += 2 * math.fsum(u[t] * u[t - j] for t in range(j, m)) / m
    if S <= 0:
        return None
    return math.sqrt(S / m)
