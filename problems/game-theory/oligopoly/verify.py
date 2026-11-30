"""Independent oracle for oligopoly, in exact fractions.

- cournot: enumerate every subset S of active firms, solve the first-order conditions of S as a linear system
  (Gaussian elimination, not the closed-form price), and keep the subset whose solution is an equilibrium: every
  q_i >= 0 on S, and no firm outside S gains from its first unit (a - c_j - bQ <= 0). Exactly one subset passes.
- stackelberg: the leader's payoff, with the follower's exact best reply plugged in, is piecewise quadratic in q_L
  with breaks where the follower exits and where the price hits 0. On each piece the oracle fits the quadratic
  through three exact evaluations and takes its vertex (clipped), then compares all candidates. No formula for the
  peaks is used.
- bertrand: the winning firm's price maximises (p - c_1)(a - p)/b over p <= c_2, found by the same generic
  three-point quadratic fit; equal lowest costs give price = cost.
"""
from fractions import Fraction as Fr
from itertools import combinations


def _q(x):
    return Fr(repr(x)) if isinstance(x, float) else Fr(x)


def _solve(M, rhs):
    n = len(M)
    A = [list(r) + [v] for r, v in zip(M, rhs)]
    for i in range(n):
        p = next(r for r in range(i, n) if A[r][i] != 0)
        A[i], A[p] = A[p], A[i]
        for r in range(n):
            if r != i and A[r][i] != 0:
                f = A[r][i] / A[i][i]
                A[r] = [x - f * y for x, y in zip(A[r], A[i])]
    return [A[i][n] / A[i][i] for i in range(n)]


def _out(qs, p, cs):
    return {"quantities": [float(q) for q in qs], "price": float(p),
            "profits": [float((p - c) * q) for q, c in zip(qs, cs)]}


def cournot(a, b, costs):
    a, b, cs = _q(a), _q(b), [_q(c) for c in costs]
    n = len(cs)
    found = []
    for k in range(n + 1):
        for S in combinations(range(n), k):
            if S:   # for i in S: b q_i + b sum_{j in S} q_j = a - c_i
                M = [[b * (1 + (i == j)) for j in S] for i in S]
                sol = _solve(M, [a - cs[i] for i in S])
            else:
                sol = []
            qs = [Fr(0)] * n
            for i, v in zip(S, sol):
                qs[i] = v
            Q = sum(qs)
            P = max(Fr(0), a - b * Q)
            if all(v >= 0 for v in sol) and all(a - cs[j] - b * Q <= 0 for j in range(n) if j not in S):
                found.append((qs, P))
    assert len({tuple(q) for q, _ in found}) == 1, found
    qs, P = found[0]
    return _out(qs, P, cs)


def _argmax_quadratic(f, lo, hi):
    """Maximiser of f on [lo, hi] when f is a quadratic there: fit through three points, then compare ends."""
    cands = [lo, hi]
    if hi > lo:
        m = (lo + hi) / 2
        y0, y1, y2 = f(lo), f(m), f(hi)
        h = (hi - lo) / 2
        curv = (y0 - 2 * y1 + y2) / (h * h)               # second derivative
        if curv < 0:
            slope_m = (y2 - y0) / (2 * h)
            v = m - slope_m / curv
            if lo < v < hi:
                cands.append(v)
    return cands


def stackelberg(a, b, leader_cost, follower_cost):
    a, b, cl, cf = _q(a), _q(b), _q(leader_cost), _q(follower_cost)
    fol = lambda ql: max(Fr(0), (a - cf - b * ql) / (2 * b))
    price = lambda ql: max(Fr(0), a - b * (ql + fol(ql)))
    lead = lambda ql: (price(ql) - cl) * ql
    top = a / b                                           # beyond this the price is 0 whatever the follower does
    breaks = sorted({Fr(0), top} | {x for x in [(a - cf) / b] if 0 < x < top})
    cands = []
    for lo, hi in zip(breaks, breaks[1:]):
        cands += _argmax_quadratic(lead, lo, hi)
    best = min(cands, key=lambda q: (-lead(q), q))
    return _out([best, fol(best)], price(best), [cl, cf])


def bertrand(a, b, costs):
    a, b, cs = _q(a), _q(b), [_q(c) for c in costs]
    lo = min(cs)
    if lo >= a:
        return _out([Fr(0)] * len(cs), a, cs)
    win = [i for i, c in enumerate(cs) if c == lo]
    if len(win) > 1:
        p = lo
    else:
        cap = min([c for c in cs if c != lo] + [a])
        prof = lambda p: (p - lo) * (a - p) / b
        p = max(_argmax_quadratic(prof, lo, cap), key=prof)
    Q = (a - p) / b
    return _out([Q / len(win) if i in win else Fr(0) for i in range(len(cs))], p, cs)
