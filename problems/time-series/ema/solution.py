"""Exponential moving average.

Recursion: e_0 = x_0, e_t = e_{t-1} + alpha * (x_t - e_{t-1}) = (1 - alpha) * e_{t-1} + alpha * x_t.
Unrolled, x_{t-k} carries weight alpha * (1 - alpha)^k (and x_0 the leftover (1 - alpha)^t), so the weight on a
past observation decays by (1 - alpha) per step.

Half-life h: (1 - alpha)^h = 1/2  =>  alpha = 1 - 2^(-1/h).

Irregular spacing: let weights decay continuously at rate 1/tau, i.e. by exp(-dt / tau) across a gap dt. The old
average keeps exp(-dt / tau) of its weight and the new observation takes the rest:

    w = 1 - exp(-dt / tau),   e <- e + w * (x - e)

On an even grid this is exactly the ordinary EMA with alpha = 1 - exp(-dt / tau). The shortcut w = dt / tau is the
first-order expansion; it is only good for dt << tau and exceeds 1 (overshoots) once dt > tau.

Time O(n), space O(n) for the output.
"""
import math


def ema(values, alpha):
    out = []
    for x in values:
        if not out:
            out.append(float(x))
        else:
            e = out[-1]
            out.append(e + alpha * (x - e))
    return out


def alpha_from_half_life(h):
    return -math.expm1(-math.log(2) / h)          # 1 - 2^(-1/h), computed without cancellation


def ema_irregular(values, times, tau):
    out = []
    for i, x in enumerate(values):
        if i == 0:
            out.append(float(x))
        else:
            w = -math.expm1(-(times[i] - times[i - 1]) / tau)      # 1 - exp(-dt / tau)
            e = out[-1]
            out.append(e + w * (x - e))
    return out
