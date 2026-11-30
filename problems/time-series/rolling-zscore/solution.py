"""Rolling z-score in O(n).

For the window of w values ending at t keep its mean and its sum of squared deviations M2 = sum (x - mean)^2.
Sliding one step replaces the oldest value x_old by x_new; with d = x_new - x_old,

    mean' = mean + d / w
    M2'   = M2 + d * ((x_new - mean') + (x_old - mean))

(the second line is "sum x^2 - w * mean^2" differenced: d*(x_new + x_old) - d*(mean' + mean)). Then

    z_t = (x_t - mean) / sqrt(M2 / (w - 1))

This is the sliding form of Welford's update. It works with deviations instead of raw sums of squares, so it avoids
most of the cancellation in "sum x^2 - (sum x)^2 / w". Rounding still accumulates slowly, so every w steps the
window is recomputed from scratch: O(w) work once per w steps, which keeps the whole thing O(n).

A window whose values are all equal has no z-score. Rounding means M2 is not reliably exactly 0 there, so it is
detected directly: the run of equal values ending at t is at least w long.

Time O(n), space O(1) beyond the output.
"""
import math


def rolling_zscore(xs, window):
    n, w = len(xs), window
    out = [None] * n
    if w < 2 or w > n:
        return out
    mean = m2 = 0.0
    run = 1                                   # length of the run of equal values ending at index t
    for t in range(1, n):
        run = run + 1 if xs[t] == xs[t - 1] else 1
        if t < w - 1:
            continue
        if (t - (w - 1)) % w == 0:            # fresh start: recompute this window exactly
            mean = sum(xs[i] for i in range(t - w + 1, t + 1)) / w
            m2 = sum((xs[i] - mean) ** 2 for i in range(t - w + 1, t + 1))
        else:                                 # slide: x_old leaves, x_new enters
            x_new, x_old = xs[t], xs[t - w]
            d = x_new - x_old
            new_mean = mean + d / w
            m2 += d * ((x_new - new_mean) + (x_old - mean))
            mean = new_mean
        if run >= w or m2 <= 0:
            continue
        out[t] = (xs[t] - mean) / math.sqrt(m2 / (w - 1))
    return out
