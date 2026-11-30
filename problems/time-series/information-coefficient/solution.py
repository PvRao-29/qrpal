"""Information coefficient: how well a signal lines up with the returns that follow it.

ic       Pearson correlation: sum (s - sbar)(r - rbar) / sqrt(sum (s - sbar)^2 * sum (r - rbar)^2).
rank_ic  Spearman correlation: replace each series by its ranks (1 = smallest, tied values share the average of
         the ranks they occupy) and take the Pearson correlation of the ranks. With ties the shortcut
         1 - 6 * sum d^2 / (n (n^2 - 1)) is wrong, so always go through the ranks.
ic_decay for lag = 1..max_lag, the Pearson correlation of the pairs (signal[t], returns[t + lag]),
         t = 0..n-1-lag. None when fewer than two pairs remain or one side is constant.

Time O(n) for ic, O(n log n) for rank_ic (the sort), O(n * max_lag) for ic_decay. Space O(n).
"""
import math


def _pearson(a, b):
    n = len(a)
    if n < 2 or max(a) == min(a) or max(b) == min(b):
        return None
    abar, bbar = sum(a) / n, sum(b) / n
    saa = sum((x - abar) ** 2 for x in a)
    sbb = sum((y - bbar) ** 2 for y in b)
    sab = sum((x - abar) * (y - bbar) for x, y in zip(a, b))
    return sab / math.sqrt(saa * sbb)


def _ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    ranks = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        shared = (i + j) / 2 + 1              # positions i..j (0-based) share the average of ranks i+1..j+1
        for k in range(i, j + 1):
            ranks[order[k]] = shared
        i = j + 1
    return ranks


def ic(signal, fwd_returns):
    return _pearson(signal, fwd_returns)


def rank_ic(signal, fwd_returns):
    return _pearson(_ranks(signal), _ranks(fwd_returns))


def ic_decay(signal, returns, max_lag):
    n = len(signal)
    out = []
    for lag in range(1, max_lag + 1):
        out.append(_pearson(signal[:n - lag], returns[lag:]) if lag < n else None)
    return out
