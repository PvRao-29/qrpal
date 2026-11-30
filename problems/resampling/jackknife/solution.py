"""The jackknife for four statistics.

theta_(i) is the statistic without x_i; bias = (n - 1)(mean theta_(i) - theta_hat) and
se^2 = (n - 1)/n sum (theta_(i) - mean theta_(i))^2.

Leave-one-out values in O(1) each, from deviations d_i = x_i - x_bar (centring first keeps every quantity of the
size of the spread, not of the level):
- mean:            m_(i) = x_bar - d_i / (n - 1)
- plugin variance: SS_(i) = SS - n d_i^2 / (n - 1)  (removing a point at deviation d moves the mean by
                   -d / (n - 1) and takes out d^2 n / (n - 1)), and V_(i) = SS_(i) / (n - 1)
- mean squared:    m_(i)^2
- median:          from the sorted data, by index arithmetic.
The jackknife is linear in its inputs, so differences theta_(i) - theta_hat are formed before averaging.

Exact facts it reproduces: for the mean, bias 0 and se = s / sqrt(n); for the plug-in variance, the bias estimate
is -s^2 / n, so the corrected estimate is the unbiased s^2; for x_bar^2 the corrected estimate is x_bar^2 - s^2/n.

Time O(n log n) (the sort, for the median), O(n) otherwise; space O(n).
"""
import math


def _median_sorted(s):
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def _loo_medians(xs):
    """Leave-one-out medians, in the order of xs."""
    n = len(xs)
    order = sorted(range(n), key=lambda i: xs[i])
    s = [xs[i] for i in order]
    out = [0.0] * n
    for rank, i in enumerate(order):
        rest = lambda j: s[j] if j < rank else s[j + 1]        # j-th smallest of the other n - 1
        m = n - 1
        out[i] = rest(m // 2) if m % 2 else (rest(m // 2 - 1) + rest(m // 2)) / 2
    return out, _median_sorted(s)


def jackknife(xs, stat):
    n = len(xs)
    if n < 2:
        return None
    xbar = math.fsum(xs) / n
    d = [x - xbar for x in xs]
    if stat == "mean":
        theta = xbar
        diff = [-di / (n - 1) for di in d]                        # theta_(i) - theta
    elif stat == "plugin_variance":
        ss = math.fsum(di * di for di in d)
        theta = ss / n
        diff = [(ss - n * di * di / (n - 1)) / (n - 1) - theta for di in d]
    elif stat == "mean_squared":
        theta = xbar * xbar
        diff = [(-di / (n - 1)) * (2 * xbar - di / (n - 1)) for di in d]   # m_(i)^2 - xbar^2
    elif stat == "median":
        loo, theta = _loo_medians(xs)
        diff = [v - theta for v in loo]
    else:
        raise ValueError(stat)
    mdiff = math.fsum(diff) / n
    bias = (n - 1) * mdiff
    se = math.sqrt((n - 1) / n * math.fsum((v - mdiff) ** 2 for v in diff))
    return [theta, bias, se]
