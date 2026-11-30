"""Independent oracle for poison-bottles: count what a strategy can distinguish, by recursion, not by the
(rounds + 1)^testers formula.

A round in which k of the t healthy testers die leaves t - k testers and one round fewer, and which k die is part of
what you observe, so  f(t, r) = sum_k C(t, k) f(t - k, r - 1),  f(t, 0) = 1  (bottles you can resolve).
min_testers scans t upwards with exact integers. The balance: one weighing splits the suspects into three groups
(left heavy, right heavy, balanced), each resolved with one weighing fewer: g(w) = 3 g(w - 1), g(0) = 1.
"""
from functools import lru_cache
from math import comb


@lru_cache(maxsize=None)
def _f(t, r):
    if r == 0:
        return 1
    return sum(comb(t, k) * _f(t - k, r - 1) for k in range(t + 1))


def max_bottles(testers, rounds):
    return _f(testers, rounds)


def min_testers(bottles, rounds):
    t = 0
    while _f(t, rounds) < bottles:
        t += 1
    return t


def min_weighings(coins):
    w, g = 0, 1
    while g < coins:
        g, w = 3 * g, w + 1
    return w
