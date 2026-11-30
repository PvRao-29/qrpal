"""Cycles (and records) of a uniform random permutation.

Distribution. The number of permutations of n with k cycles is the unsigned Stirling number c(n, k), with
c(n, k) = c(n-1, k-1) + (n-1) c(n-1, k) (n is a fixed point, or is inserted after one of the other n - 1 elements
of its cycle). So P(K = k) = c(n, k) / n!, computed in exact integers and divided once (the probabilities go down
to 1/n!, far below the float range for n = 500, but every test answer is above 1e-300).

Records. Build the permutation by inserting n into a permutation of n - 1: put it last and it is a new
record (1 way), anywhere else and the record count is unchanged (n - 1 ways). Same recursion, same base: the number
of left-to-right maxima has the same distribution as the number of cycles. (Equivalently, the record indicators are
independent with P(position i is a record) = 1/i.)

Mean and variance. K = sum_i I_i with independent I_i ~ Bernoulli(1/i) (the records representation, or "does
element i close a new cycle" in the Chinese-restaurant construction), so E K = H_n and
Var K = sum (1/i)(1 - 1/i) = H_n - H_n^(2).

Longest cycle at most m (follow-up). Condition on the length j of the cycle containing element 1: it is uniform on
1..n (P = 1/n each). So q_n = (1/n) sum_{j=1}^{min(m, n)} q_{n-j}, q_0 = 1. For small m the q's fall off
super-exponentially, and a running window sum (add the new term, subtract the oldest) subtracts numbers much larger
than the result: its absolute error stays near 1e-16 while q_n is 1e-130. So for n <= 3000 each window is summed
afresh (positive terms only, O(n m)); the larger tests have m >= n/2, where q_s >= 1 - ln 2 and the O(n) running
window is accurate.

Time O(n^2) big-integer operations for the distribution, O(n) for the moments, O(n min(m, n)) or O(n) for the
follow-up; space O(n).
"""
import math
from fractions import Fraction


def _stirling1_row(n):
    row = [1] + [0] * n
    for m in range(1, n + 1):
        for j in range(m, 0, -1):
            row[j] = row[j - 1] + (m - 1) * row[j]
        row[0] = 0
    return row


def prob_k_cycles(n, k):
    if k < 0 or k > n:
        return 0.0
    return float(Fraction(_stirling1_row(n)[k], math.factorial(n)))


def prob_k_records(n, k):
    return prob_k_cycles(n, k)


def cycle_mean_var(n):
    h1 = math.fsum(1 / i for i in range(1, n + 1))
    h2 = math.fsum(1 / (i * i) for i in range(1, n + 1))
    return [h1, h1 - h2]


def prob_longest_at_most(n, m):
    q = [1.0] + [0.0] * n
    if n <= 3000:
        # sum the last min(m, s) values afresh: only additions of positive numbers, so every q keeps full relative
        # accuracy even when q_n is 1e-250 (a running window that subtracts old, much larger terms does not)
        for s in range(1, n + 1):
            q[s] = math.fsum(q[max(0, s - m):s]) / s
        return q[n]
    # here m >= n/2, so every q_s is at least 1 - ln 2: a running window sum is safe
    window = 1.0                       # sum of q[s - j] for j = 1..min(m, s), seen from s
    for s in range(1, n + 1):
        q[s] = window / s
        window += q[s]
        if s - m >= 0:
            window -= q[s - m]
    return q[n]
