"""Secretary problem with k acceptances, by backward induction over leaders.

Facts: the candidate at position p is a leader with probability 1/p, independently of the past; a leader at m is the
overall best with probability m/n; the next leader after m is at p > m with probability m / (p (p - 1)), and there is
none with probability m/n. Only leaders can be the best, so only they are worth accepting, and you win iff you hold
the LAST leader.

After seeing a leader at m, let R(m, j) be the win probability with j picks left when that leader is not held:
    R(m, j) = m * sum_{p=m+1}^{n} B(p, j) / (p (p - 1)),
where B(p, j) is the value of arriving at a leader at p with j picks left:
    B(p, j) = max( p/n + R(p, j - 1)  [accept: win now if no later leader, plus later chances],  R(p, j)  [pass] ).
R(., 0) = 0. The answer is B(1, k). Suffix sums make it O(n k). Accepting is optimal at p with j picks left iff
p/n + R(p, j - 1) >= R(p, j); the threshold t_j is the first such p (exact fractions for thresholds, floats for the
probability).

Time O(n k), space O(n k).
"""
from fractions import Fraction


def _tables(n, k, one):
    R = [[one * 0] * (n + 2) for _ in range(k + 1)]          # R[j][m]
    B = [[one * 0] * (n + 2) for _ in range(k + 1)]
    for j in range(1, k + 1):
        suffix = one * 0
        for m in range(n, 0, -1):
            R[j][m] = m * suffix
            B[j][m] = max(one * m / n + R[j - 1][m], R[j][m])
            if m > 1:
                suffix += B[j][m] / (m * (m - 1))
    return R, B


def win_probability(n, k):
    if k >= n:
        return 1.0
    _, B = _tables(n, k, 1.0)
    return B[k][1]


def thresholds(n, k):
    R, _ = _tables(n, k, Fraction(1))
    out = []
    for j in range(1, k + 1):
        out.append(next(p for p in range(1, n + 1) if Fraction(p, n) + R[j - 1][p] >= R[j][p]))
    return out
