"""Volatility targeting without look-ahead.

For period t the only returns you may use are those strictly before t. With the trailing window
returns[t - window .. t - 1]:

    vol_t    = sample sd of the window * sqrt(P)          (annualised)
    weight_t = min(cap, target / vol_t)                   (None for t < window, or if the window has no variation)
    scaled_t = weight_t * returns[t]

realised_vol is the annualised sample sd of the scaled returns that exist (the None entries are skipped).

Time O(n * window), space O(n). (A rolling sum of squares would make it O(n) but loses digits to cancellation.)
"""
import math


def _sample_sd(xs):
    n = len(xs)
    mean = math.fsum(xs) / n
    return math.sqrt(math.fsum((x - mean) ** 2 for x in xs) / (n - 1))


def vol_target_weights(returns, window, target, periods_per_year, cap):
    out = []
    for t in range(len(returns)):
        if t < window:
            out.append(None)
            continue
        w = returns[t - window:t]
        if min(w) == max(w):
            out.append(None)
            continue
        vol = _sample_sd(w) * math.sqrt(periods_per_year)
        out.append(min(cap, target / vol))
    return out


def scaled_returns(returns, window, target, periods_per_year, cap):
    weights = vol_target_weights(returns, window, target, periods_per_year, cap)
    return [None if w is None else w * r for w, r in zip(weights, returns)]


def realised_vol(scaled, periods_per_year):
    xs = [x for x in scaled if x is not None]
    if len(xs) < 2:
        return None
    return _sample_sd(xs) * math.sqrt(periods_per_year)
