"""Independent oracle for the drunk passenger: an exact DP over the boarding process, in fractions.

At any moment at most one passenger is a "chooser" (has no seat and picks at random). When passenger d chooses,
the free seats are seat 1 and seats d+1..n (passenger 1 chooses from all n seats, which is the same set). Picking
seat 1 ends the cascade; picking seat m > d displaces passenger m, the next chooser. So
    r_1 = 1,   r_m = sum_{d < m} r_d / (n - d + 1)        (r_m = P(passenger m is displaced)),
and passenger k >= 2 sits in their own seat with probability 1 - r_k; passenger 1 does with probability 1/n.
The expected number of wrong seats is the sum of the per-passenger probabilities of not being in one's seat.
"""
from fractions import Fraction as F


def _displaced(n):
    r, acc = [F(0), F(1)], F(1, n)          # acc = sum_{d < m} r_d / (n - d + 1)
    for m in range(2, n + 1):
        r.append(acc)
        acc += r[m] / (n - m + 1)
    return r


def prob_own_seat(n, k):
    if k == 1:
        return float(F(1, n))
    return float(1 - _displaced(n)[k])


def expected_wrong_seats(n):
    r = _displaced(n)
    return float((1 - F(1, n)) + sum(r[k] for k in range(2, n + 1)))


def covers(t):
    return t["args"][0] <= 20000
