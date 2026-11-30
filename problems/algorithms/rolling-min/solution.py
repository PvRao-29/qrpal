"""Rolling minimum with a monotonic deque.

A value can never be a future minimum once a newer value at or below it has arrived: the newer one is no
larger and stays in the window longer. So keep only the candidates, oldest first; their values are then
strictly increasing. For each new value:

    1. pop candidates from the back while they are >= the new value, then append the new one;
    2. pop the front if it has left the window;
    3. the front is the minimum.

Every element is appended once and popped at most once, so the whole pass is O(n) however large the window is.
The time-based version is identical with "left the window" meaning time <= t - horizon.

Time O(n), extra space O(window) (at most the number of ticks in one window).
"""
from collections import deque


def rolling_min(xs, window):
    out = []
    cand = deque()                              # indices; xs at those indices is strictly increasing
    for i, x in enumerate(xs):
        while cand and xs[cand[-1]] >= x:
            cand.pop()
        cand.append(i)
        if cand[0] <= i - window:
            cand.popleft()
        if i >= window - 1:
            out.append(xs[cand[0]])
    return out


def rolling_min_time(times, prices, horizon):
    out = []
    cand = deque()                              # (time, price); prices strictly increasing
    for t, p in zip(times, prices):
        while cand and cand[-1][1] >= p:
            cand.pop()
        cand.append((t, p))
        while cand[0][0] <= t - horizon:
            cand.popleft()
        out.append(cand[0][1])
    return out
