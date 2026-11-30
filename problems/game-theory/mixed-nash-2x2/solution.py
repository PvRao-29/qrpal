"""Nash equilibria of a 2x2 bimatrix game.

Write the row player's gain from row 0 over row 1 against q as E(q) = q (A00 - A10) + (1 - q)(A01 - A11), and the
column player's gain from column 0 over column 1 against p as D(p) = p (B00 - B01) + (1 - p)(B10 - B11). Best
responses: p = 1 if E(q) > 0, p = 0 if E(q) < 0, anything if E(q) = 0 (and likewise q from D(p)).

A player mixes only if indifferent, so a mixed p must make the COLUMN player indifferent: D(p*) = 0, and q* solves
E(q*) = 0. The candidate strategies are p in {0, 1, p*} and q in {0, 1, q*}, with p* kept only when D is not
identically zero and its root lies strictly inside (0, 1). Every candidate pair is checked against the best-response
conditions in exact fractions.

Why the candidates suffice: if the row player uses some p outside {0, 1, p*}, the column player strictly prefers one
column, so q is pure, and the row player must be indifferent against that pure column. Then every nearby p is an
equilibrium too, so isolated equilibria always lie on the candidate grid, and in a degenerate game the grid holds
the ends of the segments.

Time and space O(1).
"""
from fractions import Fraction


def _root(gain0, gain1):
    """Root in (0, 1) of x*gain0 + (1 - x)*gain1, or None (also None if the function is identically zero)."""
    slope = gain0 - gain1
    if slope == 0:
        return None
    x = Fraction(-gain1, slope)
    return x if 0 < x < 1 else None


def nash_2x2(A, B):
    e0, e1 = A[0][0] - A[1][0], A[0][1] - A[1][1]          # row gain against column 0 / column 1
    d0, d1 = B[0][0] - B[0][1], B[1][0] - B[1][1]          # column gain against row 0 / row 1
    ps = {Fraction(0), Fraction(1)}
    qs = {Fraction(0), Fraction(1)}
    if _root(d0, d1) is not None:
        ps.add(_root(d0, d1))
    if _root(e0, e1) is not None:
        qs.add(_root(e0, e1))
    out = []
    for p in sorted(ps):
        for q in sorted(qs):
            E = q * e0 + (1 - q) * e1
            D = p * d0 + (1 - p) * d1
            row_ok = (E > 0 and p == 1) or (E < 0 and p == 0) or E == 0
            col_ok = (D > 0 and q == 1) or (D < 0 and q == 0) or D == 0
            if row_ok and col_ok:
                out.append([float(p), float(q)])
    return out
