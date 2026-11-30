"""Wald's sequential probability ratio test (SPRT) for a coin, and its expected sample size.

Each flip moves the log-likelihood ratio S by z = log(p1 / p0) for a head and log((1 - p1) / (1 - p0)) for a
tail: a random walk that drifts down under H0 and up under H1. Stop the first time S >= a = log A (decide H1)
or S <= b = log B (decide H0), with A = (1 - beta) / alpha and B = beta / (1 - alpha).

Why those thresholds: every path that stops at the top has likelihood ratio >= A, so
P1(stop at top) >= A * P0(stop at top), i.e. 1 - beta >= A alpha. Taking equality (ignoring overshoot) gives
A; the bottom is the mirror image.

Expected sample size (Wald's approximation, overshoot ignored). Two optional-stopping facts:
  (1) exp(h S_n) is a martingale when h != 0 solves p e^{h u} + (1 - p) e^{h d} = 1 (u, d the two step sizes,
      p the true heads probability). So pi e^{h a} + (1 - pi) e^{h b} = 1 with pi = P(stop at the top):
      pi = (1 - e^{h b}) / (e^{h a} - e^{h b}).
  (2) Wald's identity E[S_N] = E[N] E[z], so E[N] = (pi a + (1 - pi) b) / E[z].
h = 1 at p = p0 (pi = alpha) and h = -1 at p = p1 (pi = 1 - beta); otherwise h is found by bisection. It has
the opposite sign to the drift E[z]. When the drift is zero the formula is 0 / 0 and None is returned.

sprt: time O(len(flips)), space O(1). expected_sample_size: a few hundred function evaluations.
"""
import math


def sprt(flips, p0, p1, alpha, beta):
    upper = math.log((1.0 - beta) / alpha)
    lower = math.log(beta / (1.0 - alpha))
    head = math.log(p1 / p0)
    tail = math.log((1.0 - p1) / (1.0 - p0))
    s = 0.0
    for n, x in enumerate(flips, start=1):
        s += head if x else tail
        if s >= upper:
            return ["H1", n]
        if s <= lower:
            return ["H0", n]
    return ["continue", len(flips)]


def _nonzero_root(p, u, d, sign):
    """The root h != 0 of p e^{h u} + (1 - p) e^{h d} = 1 on the side given by sign (+1 or -1)."""
    def g(k):                                  # k > 0 is |h|
        h = sign * k
        return p * math.expm1(h * u) + (1.0 - p) * math.expm1(h * d)

    hi = 1.0
    while g(hi) <= 0.0:                        # g is convex, negative just past 0, then rises through the root
        hi *= 2.0
    lo = hi
    while g(lo) >= 0.0:
        lo *= 0.5
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if g(mid) < 0.0:
            lo = mid
        else:
            hi = mid
    return sign * 0.5 * (lo + hi)


def expected_sample_size(p0, p1, alpha, beta, p_true):
    a = math.log((1.0 - beta) / alpha)
    b = math.log(beta / (1.0 - alpha))
    u = math.log(p1 / p0)
    d = math.log((1.0 - p1) / (1.0 - p0))
    drift = p_true * u + (1.0 - p_true) * d
    if abs(drift) < 1e-12:
        return None
    h = _nonzero_root(p_true, u, d, 1.0 if drift < 0 else -1.0)
    p_top = (1.0 - math.exp(h * b)) / (math.exp(h * a) - math.exp(h * b))
    return (p_top * a + (1.0 - p_top) * b) / drift
