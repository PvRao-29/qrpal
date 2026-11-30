"""Independent oracle for hypercube walks.

- d <= 5: the whole cube. Expected hitting times solve E_v = 1 + (1/d) sum_{u ~ v} E_u (E = 0 at the target) and
  escape probabilities solve the harmonic equations h_v = (1/d) sum h_u with h = 1 at the far corner and h = 0 at the
  start, by exact rational Gaussian elimination over all 2^d vertices (no symmetry used).
- Larger d: the d + 1 distance levels (the reduction by symmetry, which the small cases confirm), solved as a full
  tridiagonal linear system by exact rational elimination, d <= 1000. For escape_prob beyond that, the series
  1 / sum_k 1/C(d-1, k) with every term evaluated separately from log-gamma values.
"""
import math
from fractions import Fraction


def _solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        piv = next(r for r in range(c, n) if M[r][c] != 0)
        M[c], M[piv] = M[piv], M[c]
        inv = 1 / M[c][c]
        M[c] = [x * inv for x in M[c]]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return [M[i][n] for i in range(n)]


def _tridiag(lower, diag, upper, rhs):
    """Exact Thomas algorithm in Fractions."""
    n = len(diag)
    c, dd = [Fraction(0)] * n, [Fraction(0)] * n
    for i in range(n):
        den = diag[i] - (lower[i] * c[i - 1] if i else 0)
        c[i] = upper[i] / den if i < n - 1 else Fraction(0)
        dd[i] = (rhs[i] - (lower[i] * dd[i - 1] if i else 0)) / den
    x = [Fraction(0)] * n
    for i in range(n - 1, -1, -1):
        x[i] = dd[i] - (c[i] * x[i + 1] if i < n - 1 else 0)
    return x


def hitting_time(d, s):
    if s == 0:
        return 0.0
    if d <= 5:
        N = 1 << d
        idx = list(range(1, N))                 # target is vertex 0
        pos = {v: i for i, v in enumerate(idx)}
        A = [[Fraction(0)] * len(idx) for _ in idx]
        for v in idx:
            A[pos[v]][pos[v]] += 1
            for k in range(d):
                u = v ^ (1 << k)
                if u:
                    A[pos[v]][pos[u]] -= Fraction(1, d)
        E = _solve(A, [Fraction(1)] * len(idx))
        return float(E[pos[(1 << s) - 1]])
    # levels 1..d, E_0 = 0: E_i - (i/d) E_{i-1} - ((d-i)/d) E_{i+1} = 1
    lower = [Fraction(-i, d) for i in range(1, d + 1)]
    upper = [Fraction(-(d - i), d) for i in range(1, d + 1)]
    diag = [Fraction(1)] * d
    E = _tridiag(lower, diag, upper, [Fraction(1)] * d)
    return float(E[s - 1])


def escape_prob(d):
    if d == 1:
        return 1.0
    if d <= 5:
        N = 1 << d
        far = N - 1
        idx = [v for v in range(N) if v not in (0, far)]
        pos = {v: i for i, v in enumerate(idx)}
        A = [[Fraction(0)] * len(idx) for _ in idx]
        b = [Fraction(0)] * len(idx)
        for v in idx:
            A[pos[v]][pos[v]] += 1
            for k in range(d):
                u = v ^ (1 << k)
                if u == far:
                    b[pos[v]] += Fraction(1, d)
                elif u != 0:
                    A[pos[v]][pos[u]] -= Fraction(1, d)
        h = _solve(A, b)
        return float(sum(h[pos[1 << k]] for k in range(d)) / d)
    if d <= 1000:
        # levels 1..d-1 with h_0 = 0, h_d = 1: h_i - (i/d) h_{i-1} - ((d-i)/d) h_{i+1} = [i = d-1] (1/d)
        n = d - 1
        lower = [Fraction(-i, d) for i in range(1, d)]
        upper = [Fraction(-(d - i), d) for i in range(1, d)]
        rhs = [Fraction(0)] * n
        rhs[-1] = Fraction(1, d)
        h = _tridiag(lower, [Fraction(1)] * n, upper, rhs)
        return float(h[0])
    # large d: each term 1/C(d-1, k) evaluated on its own from log-gamma (no running product), summed in order of
    # size; only terms above 1e-30 matter
    terms = []
    for k in range(d):
        lt = math.lgamma(k + 1) + math.lgamma(d - k) - math.lgamma(d)
        if lt > -70:
            terms.append(math.exp(lt))
    return 1.0 / math.fsum(terms)


def ehrenfest_absorb(d, w):
    if w in (0, d):
        return 0.0
    n = d - 1
    lower = [Fraction(-i, d) for i in range(1, d)]
    upper = [Fraction(-(d - i), d) for i in range(1, d)]
    E = _tridiag(lower, [Fraction(1)] * n, upper, [Fraction(1)] * n)
    return float(E[w - 1])

