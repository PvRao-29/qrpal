"""Independent oracle for mixing-time.

- pi from an exact linear solve (balance equations with sum(pi) = 1, fractions); P^n by repeated squaring in
  60-digit decimals; d(n) = (1/2) sum |P^n[start][j] - pi_j|;
- mixing_time: binary search on n (d is non-increasing), each probe an independent P^n; first an exponential
  search for an upper bound;
- spectral_gap: symmetrise the reversible chain, S = D^(1/2) P D^(-1/2) with D = diag(pi), and find all eigenvalues
  with Jacobi rotations (no trace/determinant trick); gap = 1 - max(|lambda_2|, |lambda_m|).
"""
import math
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _pi(P):
    m = len(P)
    A = [[F(P[k][c]) - (1 if k == c else 0) for k in range(m)] + [F(0)] for c in range(m)]
    A[-1] = [F(1)] * m + [F(1)]
    for c in range(m):
        piv = next(r for r in range(c, m) if A[r][c] != 0)
        A[c], A[piv] = A[piv], A[c]
        inv = 1 / A[c][c]
        A[c] = [x * inv for x in A[c]]
        for r in range(m):
            if r != c and A[r][c] != 0:
                f = A[r][c]
                A[r] = [x - f * y for x, y in zip(A[r], A[c])]
    return [A[i][m] for i in range(m)]


def _d(P, start, n, pi):
    m = len(P)
    M = [[D(repr(float(x))) for x in row] for row in P]
    v = [D(0)] * m
    v[start] = D(1)
    while n:
        if n & 1:
            v = [sum(v[k] * M[k][j] for k in range(m)) for j in range(m)]
        n >>= 1
        if n:
            M = [[sum(M[i][k] * M[k][j] for k in range(m)) for j in range(m)] for i in range(m)]
    return sum(abs(a - D(b.numerator) / D(b.denominator)) for a, b in zip(v, pi)) / 2


def tv_distance(P, start, n):
    with localcontext() as c:
        c.prec = 60
        return float(_d(P, start, n, _pi(P)))


def mixing_time(P, start, eps):
    with localcontext() as c:
        c.prec = 60
        pi, e = _pi(P), D(repr(eps))
        if _d(P, start, 0, pi) <= e:
            return 0
        hi = 1
        while _d(P, start, hi, pi) > e:
            hi *= 2
        lo = hi // 2                      # d(lo) > eps (or lo == 0, also > eps)
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if _d(P, start, mid, pi) <= e:
                hi = mid
            else:
                lo = mid
        return hi


def spectral_gap(P):
    m = len(P)
    pi = [float(x) for x in _pi(P)]
    S = [[math.sqrt(pi[i]) * P[i][j] / math.sqrt(pi[j]) for j in range(m)] for i in range(m)]
    S = [[(S[i][j] + S[j][i]) / 2 for j in range(m)] for i in range(m)]     # exact symmetry up to rounding
    for _ in range(100):
        off = max((abs(S[i][j]), i, j) for i in range(m) for j in range(m) if i < j) if m > 1 else (0, 0, 0)
        if off[0] < 1e-15:
            break
        _, p, q = off
        theta = 0.5 * math.atan2(2 * S[p][q], S[q][q] - S[p][p])
        cth, sth = math.cos(theta), math.sin(theta)
        for k in range(m):                                  # S <- J^T S J
            sp, sq = S[k][p], S[k][q]
            S[k][p], S[k][q] = cth * sp - sth * sq, sth * sp + cth * sq
        for k in range(m):
            sp, sq = S[p][k], S[q][k]
            S[p][k], S[q][k] = cth * sp - sth * sq, sth * sp + cth * sq
    eig = sorted((S[i][i] for i in range(m)), reverse=True)
    return 1 - max(abs(eig[1]), abs(eig[-1]))


TOLERANCE = {"rtol": 1e-7, "atol": 1e-9}
