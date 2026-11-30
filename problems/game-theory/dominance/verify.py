"""Independent oracle for dominance: no iteration at all.

The result of iterated strict elimination is the LARGEST product set R x C in which no row of R is strictly
dominated relative to C by any row of the whole game, and no column of C relative to R (a set with this property
can never lose a strategy during elimination, and the eliminated strategies are each dominated by a survivor).
So enumerate every product of non-empty subsets, keep those with the property, and return their union.

Mixed domination is tested differently from the reference: the strict inequalities in q change sign only at the
breakpoints q_j where q u_j + (1 - q) w_j = v_j, so it is enough to test q = 0, 1, every breakpoint in [0, 1] and
every midpoint between consecutive ones, in exact fractions.
"""
from fractions import Fraction
from itertools import combinations


def _subsets(k):
    for r in range(1, k + 1):
        yield from combinations(range(k), r)


def _beats(u, v):
    return all(a > b for a, b in zip(u, v))


def _mix_beats(u, w, v):
    pts = {Fraction(0), Fraction(1)}
    for a, b, x in zip(u, w, v):
        if a != b:
            q = Fraction(x - b, a - b)
            if 0 <= q <= 1:
                pts.add(q)
    pts = sorted(pts)
    cands = pts + [(p + q) / 2 for p, q in zip(pts, pts[1:])]
    return any(_beats([q * a + (1 - q) * b for a, b in zip(u, w)], v) for q in cands)


def _dominated(vec, others, mixed):
    if any(_beats(o, vec) for o in others):
        return True
    return mixed and any(_mix_beats(u, w, vec) for u, w in combinations(others, 2))


def _solve(A, B, mixed):
    m, n = len(A), len(A[0])
    best_r, best_c = set(), set()
    for R in _subsets(m):
        for C in _subsets(n):
            ok = all(not _dominated([A[i][j] for j in C], [[A[k][j] for j in C] for k in range(m) if k != i], mixed)
                     for i in R)
            ok = ok and all(not _dominated([B[i][j] for i in R], [[B[i][k] for i in R] for k in range(n) if k != j], mixed)
                            for j in C)
            if ok:
                best_r |= set(R)
                best_c |= set(C)
    return [sorted(best_r), sorted(best_c)]


def iterated_dominance(A, B):
    return _solve(A, B, False)


def iterated_dominance_mixed(A, B):
    return _solve(A, B, True)
