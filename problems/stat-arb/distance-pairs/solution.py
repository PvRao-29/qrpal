"""The distance method for choosing pairs.

Normalise each price path by its first price, n_t = P_t / P_0, so every path starts at 1 and reads as a cumulative
total-return index. The distance between two stocks is the sum of squared gaps between their normalised paths,
SSD = sum_t (n_a,t - n_b,t)^2. Pair selection ranks all N (N - 1) / 2 pairs by SSD and keeps the k smallest
(ties by the index pair, smallest first).

The trading rule (follow-up) uses the formation window t = 0..F-1 for the scale only: sigma is the population
standard deviation of the gap d_t = n_a,t - n_b,t over that window. From t = F on, a flat book opens when |d_t| >
threshold * sigma, shorting the stock that is ahead (position -1 when d > 0, +1 when d < 0); an open position
closes when the gap reaches or crosses zero, and the bar that closes a position opens nothing.

Time: O(n) per pair, O(N^2 n + N^2 log N) for the selection. Space O(N^2) for the list of pairs.
"""
import math


def normalised_path(prices):
    if not prices or prices[0] <= 0:
        return None
    p0 = prices[0]
    return [p / p0 for p in prices]


def ssd(prices_a, prices_b):
    a, b = normalised_path(prices_a), normalised_path(prices_b)
    if a is None or b is None or len(a) != len(b):
        return None
    return math.fsum((u - v) ** 2 for u, v in zip(a, b))


def closest_pairs(prices, k):
    n = len(prices)
    scored = []
    for i in range(n):
        for j in range(i + 1, n):
            scored.append((ssd(prices[i], prices[j]), i, j))
    scored.sort()
    return [[i, j] for _, i, j in scored[:k]]


def divergence_positions(prices_a, prices_b, formation, threshold):
    a, b = normalised_path(prices_a), normalised_path(prices_b)
    if a is None or b is None or len(a) != len(b) or not 2 <= formation <= len(a):
        return None
    d = [u - v for u, v in zip(a, b)]
    m = math.fsum(d[:formation]) / formation
    var = math.fsum((x - m) ** 2 for x in d[:formation]) / formation
    if var <= 0:
        return None
    band = threshold * math.sqrt(var)
    pos, out = 0, []
    for t in range(formation, len(d)):
        if pos == 1 and d[t] >= 0 or pos == -1 and d[t] <= 0:
            pos = 0
        elif pos == 0:
            if d[t] > band:
                pos = -1
            elif d[t] < -band:
                pos = 1
        out.append(pos)
    return out
