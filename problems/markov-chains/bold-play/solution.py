"""Bold play.

First bet. From x <= 1/2 you stake x: win -> 2x, lose -> 0. From x >= 1/2 you stake 1 - x: win -> 1, lose -> 2x - 1.

    f(x) = p f(2x)             (x <= 1/2)
    f(x) = p + q f(2x - 1)     (x >= 1/2),        f(0) = 0, f(1) = 1.

Doubling x shifts its binary expansion x = 0.b1 b2 b3 ... one place left, so the recursion walks along the digits:
a 0 multiplies the weight by p, a 1 adds weight * p and multiplies the weight by q. For x = k / 2^m the walk ends
after at most m digits (doubling and 2x - 1 are exact in floating point for such x):

    f(x) = sum over j with b_j = 1 of  p * prod_{i < j} (p if b_i = 0 else q).

Units. With fortune j of n the same equations read f(j) = p f(2j) (2j <= n) and f(j) = p + q f(2j - n) (2j > n):
f(j) = c_j + d_j f(next(j)) with (c, d) = (0, p) or (p, q). The sequence of fortunes either reaches n (success
after a win at j = n/2) or, since there are finitely many fortunes, enters a cycle j_mu, ..., j_{L-1}. Around the
cycle f(j_mu) = A + B f(j_mu) with A = sum_t (prod_{s<t} d_s) c_t and B = prod d, so f(j_mu) = A / (1 - B).
Every cycle contains a step of each kind, so B <= p q <= 1/4 and there is no cancellation. Then go back through
the steps before the cycle: f(j_t) = c_t + d_t f(j_{t+1}).

Timid play is gambler's ruin with r = q / p: (1 - r^k) / (1 - r^n), and k / n when p = 1/2.

Time O(m) for Part 1; O(length of the orbit) <= O(n) for bold_play_units, with O(n) memory for the visit marks.
"""
from array import array
import math


def bold_play_success(x, p):
    q = 1.0 - p
    total, weight = 0.0, 1.0
    while 0.0 < x < 1.0:
        if x <= 0.5:                  # stake everything
            weight *= p
            x = 2.0 * x
        else:                         # stake just enough to reach 1
            total += weight * p
            weight *= q
            x = 2.0 * x - 1.0
    if x >= 1.0:
        total += weight
    return total


def bold_play_units(k, n, p):
    if k <= 0:
        return 0.0
    if k >= n:
        return 1.0
    q = 1.0 - p
    seen = array("i", [-1]) * (n + 1)     # first index at which each fortune was visited
    up = bytearray()                       # 1 if 2j > n at that step (stake n - j), 0 if 2j <= n (stake j)
    j = k
    while j != n and seen[j] < 0:
        seen[j] = len(up)
        if 2 * j <= n:
            up.append(0)
            j = 2 * j
        else:
            up.append(1)
            j = 2 * j - n
    if j == n:                             # reached the goal: the expansion terminated
        tail, start = 1.0, len(up)
    else:                                  # entered a cycle at index seen[j]
        start = seen[j]
        A, D = 0.0, 1.0
        for t in range(start, len(up)):
            if up[t]:
                A += D * p
                D *= q
            else:
                D *= p
        tail = A / (1.0 - D)
    f = tail
    for t in range(start - 1, -1, -1):     # the steps before the cycle (or all steps, if the goal was reached)
        f = p + q * f if up[t] else p * f
    return f


def timid_play_success(k, n, p):
    if k <= 0:
        return 0.0
    if k >= n:
        return 1.0
    if p == 0.5:
        return k / n
    if p > 0.5:
        x = math.log1p((1.0 - 2.0 * p) / p)               # ln(q / p) < 0
        return math.expm1(k * x) / math.expm1(n * x)
    y = math.log1p((2.0 * p - 1.0) / (1.0 - p))           # ln(p / q) < 0
    return math.exp((n - k) * y) * math.expm1(k * y) / math.expm1(n * y)


def bold_beats_timid(k, n, p):
    return bold_play_units(k, n, p) > (1.0 + 1e-9) * timid_play_success(k, n, p)
