"""Independent oracle for lp-duality: vertex enumeration in exact fractions, no simplex and no complementary
slackness.

- lp_max: the LP is bounded iff the dual {y >= 0, A^T y >= c} is non-empty (the primal is feasible at x = 0). Both
  polyhedra are pointed, so each is non-empty iff it has a vertex. Enumerate the vertices of each (choose n, resp. m,
  of the inequalities to hold with equality, solve, keep the feasible solutions); the value is the best primal vertex.
- dual_certificate: x is optimal iff it is feasible and c.x equals the optimum; the certificate is then the dual
  optimal vertex (unique when the optimal primal vertex is nondegenerate), found by minimising b.y over the dual
  vertices. check() confirms strong duality (max over primal vertices = min over dual vertices) on random LPs.
"""
from fractions import Fraction
from itertools import combinations
import random


def _q(v):
    return Fraction(repr(v)) if isinstance(v, float) else Fraction(v)


def _solve(M, rhs):
    k = len(M)
    a = [list(r) + [v] for r, v in zip(M, rhs)]
    for i in range(k):
        p = next((r for r in range(i, k) if a[r][i] != 0), None)
        if p is None:
            return None
        a[i], a[p] = a[p], a[i]
        for r in range(k):
            if r != i and a[r][i] != 0:
                f = a[r][i] / a[i][i]
                a[r] = [u - f * w for u, w in zip(a[r], a[i])]
    return [a[i][k] / a[i][i] for i in range(k)]


def _vertices(G, h):
    """Vertices of {z : G z <= h} (G includes the sign constraints)."""
    d = len(G[0])
    out = set()
    for rows in combinations(range(len(G)), d):
        z = _solve([G[r] for r in rows], [h[r] for r in rows])
        if z is not None and all(sum(g * v for g, v in zip(G[r], z)) <= h[r] for r in range(len(G))):
            out.add(tuple(z))
    return out


def _primal(c, A, b):
    m, n = len(A), len(c)
    G = [[_q(v) for v in row] for row in A] + [[Fraction(-int(i == j)) for j in range(n)] for i in range(n)]
    return _vertices(G, [_q(v) for v in b] + [Fraction(0)] * n)


def _dual(c, A, b):
    m, n = len(A), len(c)
    G = [[-_q(A[i][j]) for i in range(m)] for j in range(n)] + [[Fraction(-int(i == k)) for k in range(m)] for i in range(m)]
    return _vertices(G, [-_q(v) for v in c] + [Fraction(0)] * m)


def lp_max(c, A, b):
    if not _dual(c, A, b):
        return None
    return float(max(sum(_q(ci) * v for ci, v in zip(c, z)) for z in _primal(c, A, b)))


def dual_certificate(c, A, b, x):
    m, n = len(A), len(c)
    tol = 1e-9
    if any(v < -tol for v in x) or any(sum(A[i][j] * x[j] for j in range(n)) > b[i] + tol for i in range(m)):
        return None
    D = _dual(c, A, b)
    if not D:
        return None
    best = min(sum(_q(bi) * v for bi, v in zip(b, y)) for y in D)
    cx = sum(c[j] * x[j] for j in range(n))
    if abs(cx - float(best)) > 1e-9 * (1 + abs(cx)):
        return None
    opt = [y for y in D if sum(_q(bi) * v for bi, v in zip(b, y)) == best]
    assert len(opt) == 1, "dual optimum not unique: the candidate vertex is degenerate"
    return [float(v) for v in opt[0]]


def check(ref):
    rng = random.Random(9)
    fails = []
    for _ in range(40):
        m, n = rng.randint(1, 4), rng.randint(1, 4)
        A = [[rng.randint(-3, 6) for _ in range(n)] for _ in range(m)]
        b = [rng.randint(0, 10) for _ in range(m)]
        c = [rng.randint(-3, 6) for _ in range(n)]
        P, D = _primal(c, A, b), _dual(c, A, b)
        v = ref["lp_max"](c, A, b)
        if not D:
            if v is not None:
                fails.append(f"bounded answer {v} for an LP whose dual is infeasible: {c}, {A}, {b}")
            continue
        hi = max(sum(Fraction(ci) * z for ci, z in zip(c, p)) for p in P)
        lo = min(sum(Fraction(bi) * z for bi, z in zip(b, y)) for y in D)
        if hi != lo:
            fails.append(f"strong duality fails in the oracle: {hi} vs {lo}")
        if v is None or abs(v - float(hi)) > 1e-9 * (1 + abs(v)):
            fails.append(f"lp_max {v} differs from the vertex optimum {float(hi)} on {c}, {A}, {b}")
    return fails
