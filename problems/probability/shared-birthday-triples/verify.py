"""Independent oracle for shared-birthday-triples: count one day at a time, in exact integers.

ways_j(k) = number of ways to give k labelled people birthdays among the first j days with no day used m or more
times. Choosing which t < m of the k people take day j:
    ways_j(k) = sum_{t=0}^{min(k, m-1)} C(k, t) ways_{j-1}(k - t),   ways_0(k) = [k == 0].
(These are n! times the coefficients of (sum_{t<m} x^t / t!)^d.) P(some day has >= m) = 1 - ways_d(n) / d^n.
One pass gives the counts for every n at once, which the follow-up scans.
"""
from fractions import Fraction as F
from math import comb


def _ways(d, m, K):
    w = [1] + [0] * K
    for _ in range(d):
        w = [sum(comb(k, t) * w[k - t] for t in range(min(k, m - 1) + 1)) for k in range(K + 1)]
    return w


def prob_multi_birthday(n, d, m):
    if n > d * (m - 1):
        return 1.0
    return float(1 - F(_ways(d, m, n)[n], d ** n))


def min_people_multi(d, m, q):
    if q >= 1:
        return d * (m - 1) + 1
    K = d * (m - 1)
    w, q = _ways(d, m, K), F(q)
    for n in range(K + 1):
        if 1 - F(w[n], d ** n) >= q:
            return n
    return K + 1
