"""Independent oracle for craps, in exact fractions.

Count the ways to make each sum by enumerating all n^2 ordered pairs of faces (not the min(k-1, 2n+1-k) formula).
Once a point is set, the only throws that settle the game are the point and n + 1, and each of those pair outcomes
is equally likely, so P(win | point) = #pairs summing to the point / #pairs summing to the point or to n + 1.
The first throw is classified pair by pair. check() also plays the whole game by Monte Carlo for casino dice.
Enumeration covers n <= 400.
"""
from collections import Counter
from fractions import Fraction as F


def _counts(n):
    return Counter(a + b for a in range(1, n + 1) for b in range(1, n + 1))


def point_win_prob(n, point):
    c = _counts(n)
    return float(F(c[point], c[point] + c[n + 1]))


def craps_win_prob(n):
    c, total, win = _counts(n), n * n, F(0)
    for s, ways in c.items():
        if s in (n + 1, 2 * n - 1):
            win += F(ways, total)
        elif s in (2, 3, 2 * n):
            continue
        else:
            win += F(ways, total) * F(c[s], c[s] + c[n + 1])
    return float(win)


def covers(t):
    return t["args"][0] <= 400


def check(ref):
    import random
    rng, N, wins = random.Random(8), 300000, 0
    for _ in range(N):
        s = rng.randint(1, 6) + rng.randint(1, 6)
        if s in (7, 11):
            wins += 1
        elif s not in (2, 3, 12):
            while True:
                t = rng.randint(1, 6) + rng.randint(1, 6)
                if t == s:
                    wins += 1
                    break
                if t == 7:
                    break
    p = ref["craps_win_prob"](6)
    return [] if abs(wins / N - p) < 4 * (p * (1 - p) / N) ** 0.5 else [f"simulated craps {wins / N} vs {p}"]
