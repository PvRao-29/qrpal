"""Condition on the first step.

A before B. One state ("neither yet"). x = a * 1 + b * 0 + (1 - a - b) x, so x = a / (a + b): the empty rounds
drop out.

Both faces. After the first toss you hold one face and wait for the other: a geometric wait with mean 1/q after
a head and 1/p after a tail. E = 1 + p / q + q / p.

Crossing. Let t_k be the expected time from k to k + 1. From 0 the step is forced, t_0 = 1. From 0 < k < n: one
step, and with probability q you land on k - 1 and must first come back to k (t_{k-1}) and then try again (t_k):

    t_k = 1 + q (t_{k-1} + t_k)    =>    t_k = (1 + q t_{k-1}) / p.

The answer is t_0 + ... + t_{n-1}. For p = 1/2, t_k = 2k + 1 and the sum is n^2. Every term is positive, so the
recursion is numerically stable.

Time O(1), O(1) and O(n); space O(1).
"""


def prob_before(a, b):
    return a / (a + b)


def expected_until_both(p):
    q = 1.0 - p
    return 1.0 + p / q + q / p


def expected_crossing(n, p):
    q = 1.0 - p
    t, total = 1.0, 1.0                 # t_0 = 1
    for _ in range(1, n):
        t = (1.0 + q * t) / p
        total += t
    return total
