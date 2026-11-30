"""Static replication of a piecewise-linear payoff.

Let s_0, ..., s_m be the slopes of f on [x_0, x_1], ..., [x_{m-1}, x_m] and s_m = final_slope on [x_m, inf).
A call struck at K adds a slope of +1 to the right of K and nothing to the left, so
    f(S) = f(0) * 1 + s_0 * S + sum_{i=1..m} (s_i - s_{i-1}) * max(S - x_i, 0):
the bond fixes the value at 0, the stock the first slope, and each call the change of slope at its kink.
Price: f(0) e^{-rT} + s_0 S e^{-qT} + sum_i w_i C_i.

With puts (slope -1 to the left of K, nothing to the right), start from the last ray instead:
    f(S) = (f(x_m) - s_m x_m) + s_m S + sum_i (s_i - s_{i-1}) max(x_i - S, 0),
the same weights; the bond and stock legs change by put-call parity.

Time O(m), space O(m).
"""
import math


def _slopes(xs, ys, final_slope):
    return [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(len(xs) - 1)] + [float(final_slope)]


def replicate(xs, ys, final_slope):
    s = _slopes(xs, ys, final_slope)
    return [float(ys[0]), s[0], [s[i] - s[i - 1] for i in range(1, len(s))]]


def replication_price(xs, ys, final_slope, S, T, r, q, calls):
    bonds, shares, w = replicate(xs, ys, final_slope)
    return bonds * math.exp(-r * T) + shares * S * math.exp(-q * T) + sum(a * c for a, c in zip(w, calls))


def replicate_puts(xs, ys, final_slope):
    s = _slopes(xs, ys, final_slope)
    return [ys[-1] - s[-1] * xs[-1], s[-1], [s[i] - s[i - 1] for i in range(1, len(s))]]
