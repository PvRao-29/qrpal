"""Maximum entropy with a mean constraint: exponential tilting, solved by bisection on the tilt.

Maximise H(p) = -sum p_k ln p_k subject to sum p_k = 1 and sum x_k p_k = m. Lagrange: -ln p_k - 1 - a - lam x_k = 0,
so p_k is proportional to exp(lam x_k): a geometric distribution on {0..n} (x_k = k), truncated at n. The mean
M(lam) = sum x_k e^{lam x_k} / sum e^{lam x_k} is increasing (its derivative is the tilted variance), so the
equation M(lam) = m has one root, found by bisection. lam = 0 gives the uniform distribution and mean n/2.

Minimum relative entropy to a prior q (follow-up) is the same with p_k proportional to q_k exp(lam x_k): maximum
entropy is the special case of a uniform prior. If m is the smallest (largest) value, the limit lam -> -inf (+inf)
puts the prior's mass on the scenarios with that value; outside the range there is no solution (None).

Numerics: weights exp(lam (x_k - x_ref)) with x_ref the value nearest the target end, so the largest weight is 1.
Bisection compares the target with the mean measured from the near end of the range, which is a sum of positive
terms: the mean is then accurate to a relative 1e-16 even when m is within 1e-9 of an end.

Time O(n * 200) (bisection steps); space O(n).
"""
import math


def _tilt(xs, logq, m):
    lo_x, hi_x = min(xs), max(xs)
    if m < lo_x or m > hi_x:
        return None
    if lo_x == hi_x:
        return [math.exp(l) for l in logq]
    if m == lo_x or m == hi_x:
        idx = [k for k, x in enumerate(xs) if x == m]
        tot = math.fsum(math.exp(logq[k]) for k in idx)
        out = [0.0] * len(xs)
        for k in idx:
            out[k] = math.exp(logq[k]) / tot
        return out
    low_end = (m - lo_x) <= (hi_x - m)
    target = (m - lo_x) if low_end else (hi_x - m)
    dist = [(x - lo_x) if low_end else (hi_x - x) for x in xs]      # >= 0, distance from the near end

    def probs(t):                      # t >= 0 tilts toward the near end: weight q exp(-t * dist)
        a = [l - t * d for l, d in zip(logq, dist)]
        mx = max(a)
        w = [math.exp(v - mx) for v in a]
        z = math.fsum(w)
        return [v / z for v in w]

    def mean_dist(t):
        return math.fsum(p * d for p, d in zip(probs(t), dist))

    lo, hi = -1.0, 1.0                 # bracket the root of mean_dist(t) = target (mean_dist decreasing in t)
    while mean_dist(lo) < target:
        lo *= 2
    while mean_dist(hi) > target:
        hi *= 2
    for _ in range(300):
        mid = (lo + hi) / 2
        if mid in (lo, hi):
            break
        if mean_dist(mid) > target:
            lo = mid
        else:
            hi = mid
    return probs((lo + hi) / 2)


def maxent_mean(n, m):
    return _tilt(list(range(n + 1)), [0.0] * (n + 1), m)


def tilt_to_mean(values, prior, m):
    return _tilt(values, [math.log(q) for q in prior], m)
