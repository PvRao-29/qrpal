"""Spread z-scores with the two window conventions, and what including today does to them.

Spread s_t = y_t - beta x_t. With the window W_t and its mean m and sample standard deviation sd (divisor w - 1):
    include_today = True:   W_t = s_{t-w+1}, ..., s_t       (defined for t >= w - 1)
    include_today = False:  W_t = s_{t-w}, ..., s_{t-1}     (defined for t >= w)
    z_t = (s_t - m) / sd, None where the window is not full or sd = 0.

Including today pulls the mean toward s_t and inflates sd, so the z-score is squashed. If z is today's score
against the k = w - 1 other points of the inclusive window (their own mean and sample sd), d = s_t - m_k = z sd_k,
the new mean is m_k + d / w and the new sum of squares is (k - 1) sd_k^2 + d^2 k / w, so
    z_incl = (k / w) z / sqrt((k - 1 + z^2 k / w) / (w - 1)),
increasing in z and bounded by its limit (w - 1) / sqrt(w): with w = 4 no point can score above 1.5.

Time O(n w) (two passes per window; running sums would give O(n)). Space O(n).
"""
import math


def spread_zscores(y, x, beta, window, include_today):
    s = [v - beta * u for u, v in zip(x, y)]
    out = []
    for t in range(len(s)):
        lo = t - window + 1 if include_today else t - window
        hi = t + 1 if include_today else t
        if lo < 0:
            out.append(None)
            continue
        w = s[lo:hi]
        m = math.fsum(w) / window
        var = math.fsum((v - m) ** 2 for v in w) / (window - 1)
        out.append(None if var <= 0 else (s[t] - m) / math.sqrt(var))
    return out


def inclusive_z(z_excluded, window):
    w, k = window, window - 1
    return (k / w) * z_excluded / math.sqrt((k - 1 + z_excluded ** 2 * k / w) / (w - 1))


def max_abs_z(window):
    return (window - 1) / math.sqrt(window)
