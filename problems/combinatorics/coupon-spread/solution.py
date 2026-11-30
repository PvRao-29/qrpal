"""Coupon collector: the spread of the waiting time and the chance of finishing by a deadline.

Variance. T = sum of independent geometric waits G_i, where G_i (the wait for a new coupon when n - i + 1 are still
missing) has success probability p_i = (n - i + 1)/n. Var G = (1 - p)/p^2, so
    Var T = sum_{k=1}^{n} (1 - k/n) / (k/n)^2 = n^2 sum 1/k^2 - n sum 1/k = n^2 H_n^(2) - n H_n.
Summed with fsum; the two terms are of different orders (n^2 pi^2/6 versus n ln n), so there is no cancellation.

Deadline. The number of distinct coupons seen is a Markov chain on 0..n that moves up with probability (n - j)/n.
Run it for m draws: P(T <= m) = P(chain at n after m draws). Every update adds non-negative numbers, so tiny
probabilities keep their relative accuracy; the inclusion-exclusion formula
P(T <= m) = sum_j (-1)^j C(n, j) (1 - j/n)^m is exact in principle but cancels catastrophically in floats.
P(T = m) = P(exactly n - 1 seen after m - 1 draws) * (1/n), read off the same chain (no subtraction of two close
probabilities).

Follow-up, unequal probabilities: P(T > t) = sum_{S nonempty} (-1)^{|S|+1} (1 - p_S)^t by inclusion-exclusion over the
set S of types still missing at time t. Summing over t: E T = sum_S (-1)^{|S|+1} / p_S, and since
sum_t (2t + 1) q^t = (1 + q)/(1 - q)^2, E T^2 = sum_S (-1)^{|S|+1} (2 - p_S) / p_S^2. Var = E T^2 - (E T)^2.

Time O(n) for the variance, O(n m) for the deadline, O(2^r) for the follow-up; space O(n).
"""
import math


def variance_draws(n):
    h1 = math.fsum(1.0 / k for k in range(1, n + 1))
    h2 = math.fsum(1.0 / (k * k) for k in range(1, n + 1))
    return n * n * h2 - n * h1


def _chain(n, steps):
    d = [0.0] * (n + 1)
    d[0] = 1.0
    for _ in range(steps):
        new = [0.0] * (n + 1)
        for j, v in enumerate(d):
            if v:
                if j < n:
                    new[j + 1] += v * (n - j) / n
                new[j] += v * j / n
        d = new
    return d


def prob_done_by(n, m):
    return _chain(n, m)[n]


def prob_done_at(n, m):
    if m < 1:
        return 0.0
    return _chain(n, m - 1)[n - 1] / n


def variance_unequal(probs):
    r = len(probs)
    et, et2 = 0.0, 0.0
    terms1, terms2 = [], []
    for mask in range(1, 1 << r):
        p = math.fsum(probs[i] for i in range(r) if mask >> i & 1)
        sign = 1 if bin(mask).count("1") % 2 else -1
        terms1.append(sign / p)
        terms2.append(sign * (2 - p) / (p * p))
    et, et2 = math.fsum(terms1), math.fsum(terms2)
    return et2 - et * et
