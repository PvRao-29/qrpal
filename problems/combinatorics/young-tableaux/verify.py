"""Independent oracle for Young tableaux, without hook lengths.

- tableaux, small shapes (at most 20000 sub-shapes): the branching rule f(lambda) = sum over removable corners of
  f(lambda - corner) (the cell holding n is a corner), memoised. Larger shapes: Frobenius' determinant
  f^lambda = n! det[ 1/(lambda_i - i + j)! ]_{i,j <= rows} in exact rationals (1/k! = 0 for k < 0).
- prob_ordered_count: n <= 10 by brute force over the distinct orders of the ballots, checking the running counts;
  otherwise the oracle's tableau count over the multinomial.
- total_tableaux: n <= 30 by summing the branching-rule count over every partition of n; beyond that, the number of
  involutions by its explicit sum over the number k of 2-cycles, sum_k n! / (k! 2^k (n - 2k)!).
"""
import itertools
import math
from fractions import Fraction
from functools import lru_cache


@lru_cache(maxsize=None)
def _branch(shape):
    if sum(shape) == 0:
        return 1
    tot = 0
    for i, r in enumerate(shape):
        if r > 0 and (i + 1 == len(shape) or shape[i + 1] < r):
            s = list(shape)
            s[i] -= 1
            tot += _branch(tuple(s))
    return tot


def _subshapes(rows):
    out = 1
    for r in rows:
        out *= r + 1
    return out


def _frobenius(rows):
    n, L = sum(rows), len(rows)
    inv_fact = lambda k: Fraction(1, math.factorial(k)) if k >= 0 else Fraction(0)
    M = [[inv_fact(rows[i] - i + j) for j in range(L)] for i in range(L)]
    det = Fraction(1)
    for c in range(L):
        piv = next((r for r in range(c, L) if M[r][c] != 0), None)
        if piv is None:
            return 0
        if piv != c:
            M[c], M[piv] = M[piv], M[c]
            det = -det
        det *= M[c][c]
        for r in range(c + 1, L):
            f = M[r][c] / M[c][c]
            if f:
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return int(det * math.factorial(n))


def tableaux(shape):
    rows = [x for x in shape if x > 0]
    if any(rows[i] < rows[i + 1] for i in range(len(rows) - 1)):
        return 0
    if not rows:
        return 1
    if _subshapes(rows) <= 20000:
        return _branch(tuple(rows))
    return _frobenius(rows)


def prob_ordered_count(votes):
    n = sum(votes)
    if n <= 10:
        word = [i for i, a in enumerate(votes) for _ in range(a)]
        orders = set(itertools.permutations(word))
        good = 0
        for o in orders:
            c, ok = [0] * len(votes), True
            for x in o:
                c[x] += 1
                if any(c[i] < c[i + 1] for i in range(len(c) - 1)):
                    ok = False
                    break
            good += ok
        return good / len(orders)
    if any(votes[i] < votes[i + 1] for i in range(len(votes) - 1)):
        return 0.0
    multi = math.factorial(n)
    for a in votes:
        multi //= math.factorial(a)
    return float(Fraction(tableaux(votes), multi))


def _partitions(n, maxp=None):
    if maxp is None:
        maxp = n
    if n == 0:
        yield ()
        return
    for p in range(min(n, maxp), 0, -1):
        for rest in _partitions(n - p, p):
            yield (p,) + rest


def total_tableaux(n):
    if n <= 30:
        return sum(_branch(lam) for lam in _partitions(n))
    return sum(math.factorial(n) // (math.factorial(k) * 2 ** k * math.factorial(n - 2 * k)) for k in range(n // 2 + 1))
