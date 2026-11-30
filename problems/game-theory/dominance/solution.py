"""Iterated elimination of strictly dominated strategies.

Keep the sets R (rows) and C (columns) still alive. A row i is removed when some other live row k has
A[k][j] > A[i][j] for every live column j; columns likewise with B. Sweep until a full pass removes nothing.
Strict dominance survives the removal of opponent strategies (a dominance on a set of columns is still a dominance
on any subset), so whatever is removable stays removable and the fixed point does not depend on the order.

Mixed follow-up: row i is dominated by the mixture q*k + (1-q)*l iff some q in [0, 1] satisfies, for every live
column j,  q (A[k][j] - A[l][j]) > A[i][j] - A[l][j]. Each inequality bounds q from one side (strictly), or holds
or fails outright when the coefficient is 0, so the feasible set is an interval: intersect them in exact
fractions and test that the interval is non-empty. q = 0 or 1 covers domination by a pure strategy.

Time O(passes * m^2 * n) for the pure version (passes <= m + n), O(passes * m^3 * n) with pairs; space O(m + n).
"""
from fractions import Fraction


def _rows_of(M, rows, cols):
    return {i: [M[i][j] for j in cols] for i in rows}


def _cols_of(M, rows, cols):
    return {j: [M[i][j] for i in rows] for j in cols}


def _pure(vec, others):
    return any(all(a > b for a, b in zip(o, vec)) for o in others)


def _mixture(vec, u, w):
    """Is there q in [0, 1] with q*u + (1-q)*w > vec componentwise (strictly)?"""
    lo, lo_open, hi, hi_open = Fraction(0), False, Fraction(1), False
    for x, a, b in zip(vec, u, w):
        coef, rhs = a - b, x - b               # need q * coef > rhs
        if coef == 0:
            if not 0 > rhs:
                return False
        elif coef > 0:
            t = Fraction(rhs, coef)
            if t > lo or (t == lo and not lo_open):
                lo, lo_open = t, True
        else:
            t = Fraction(rhs, coef)            # q < t
            if t < hi or (t == hi and not hi_open):
                hi, hi_open = t, True
    return lo < hi or (lo == hi and not lo_open and not hi_open)


def _dominated(vec, others, mixed):
    if _pure(vec, others):
        return True
    if mixed:
        for a in range(len(others)):
            for b in range(a + 1, len(others)):
                if _mixture(vec, others[a], others[b]):
                    return True
    return False


def _solve(A, B, mixed):
    rows, cols = list(range(len(A))), list(range(len(A[0])))
    changed = True
    while changed:
        changed = False
        R = _rows_of(A, rows, cols)
        for i in rows:
            if _dominated(R[i], [R[k] for k in rows if k != i], mixed):
                rows.remove(i)
                changed = True
                break
        C = _cols_of(B, rows, cols)
        for j in cols:
            if _dominated(C[j], [C[k] for k in cols if k != j], mixed):
                cols.remove(j)
                changed = True
                break
    return [rows, cols]


def iterated_dominance(A, B):
    return _solve(A, B, False)


def iterated_dominance_mixed(A, B):
    return _solve(A, B, True)
