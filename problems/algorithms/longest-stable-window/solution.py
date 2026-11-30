"""Longest run with max - min <= limit: a sliding window with two monotonic deques.

If a run [left, right] is stable, so is every run inside it. So for each right end the best left end only moves
forward as right advances: a two-pointer window. The window needs its own max and min after every move, which
is what two monotonic deques give in O(1) amortised:

    highs: indices whose prices are strictly decreasing  -> front is the window max
    lows:  indices whose prices are strictly increasing  -> front is the window min

Extend right by one, repair both deques, then advance left while max - min > limit, dropping deque fronts that
fall out. Each index enters and leaves each deque at most once.

The first longest run is recorded by replacing the best only on a strictly longer window.

Time O(n), extra space O(n) in the worst case (a deque can hold a whole monotone run).
"""
from collections import deque


def longest_stable_range(prices, limit):
    highs, lows = deque(), deque()
    left = 0
    best_len, best = 0, None
    for right, p in enumerate(prices):
        while highs and prices[highs[-1]] <= p:
            highs.pop()
        highs.append(right)
        while lows and prices[lows[-1]] >= p:
            lows.pop()
        lows.append(right)
        while prices[highs[0]] - prices[lows[0]] > limit:
            left += 1
            if highs[0] < left:
                highs.popleft()
            if lows[0] < left:
                lows.popleft()
        if right - left + 1 > best_len:
            best_len = right - left + 1
            best = [left, right]
    return best


def longest_stable(prices, limit):
    best = longest_stable_range(prices, limit)
    return 0 if best is None else best[1] - best[0] + 1
