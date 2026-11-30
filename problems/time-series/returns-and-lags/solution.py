"""Returns, lags and forward returns, with one timestamp convention.

Every number lives at the index of the time it becomes known. The return of period t runs from close t-1 to
close t, so it is stored at index t (index 0 has none):

    simple_returns[t] = P_t / P_{t-1} - 1          log_returns[t] = ln(P_t / P_{t-1})

lagged(xs, k)[t] = xs[t - k]: what was known k periods ago (None for t < k). Lagging can never leak the future.

forward_returns(prices, h)[t] = P_{t+h} / P_t - 1: the return a signal formed at close t tries to predict. It is
the backward h-period return stored at t + h, moved back to t, so it is the only one of these that looks ahead,
and it must only ever be used as the target. Over h periods simple returns compound, log returns add:

    1 + forward[t] = prod_{j=1..h} (1 + simple[t + j]) = exp(sum_{j=1..h} log[t + j])

Time O(n), space O(n) for the output.
"""
import math


def simple_returns(prices):
    return [None] + [prices[t] / prices[t - 1] - 1 for t in range(1, len(prices))] if prices else []


def log_returns(prices):
    return [None] + [math.log(prices[t] / prices[t - 1]) for t in range(1, len(prices))] if prices else []


def lagged(xs, k):
    n = len(xs)
    return [xs[t - k] if t >= k else None for t in range(n)]


def forward_returns(prices, h):
    n = len(prices)
    return [prices[t + h] / prices[t] - 1 if t + h < n else None for t in range(n)]
