"""Independent oracle for mixed-nash-2x2: brute force over exact rational strategies.

Payoffs are integers of absolute value <= 20, so any indifference mixture is a fraction with denominator at most 80.
The oracle scans every fraction a/b in [0, 1] with b <= 80, keeps the values allowed by the stated rule (pure, or
leaving the opponent exactly indifferent when the opponent is not indifferent everywhere), and tests each pair
against the DEFINITION of equilibrium: the expected payoff of the profile is at least that of every pure deviation,
computed as a full double sum over the four cells.

check() verifies that nondegenerate random games always have an odd number of equilibria (1 or 3) and that every
returned profile is an equilibrium.
"""
from fractions import Fraction
import random


def _fracs(bound=80):
    s = {Fraction(a, b) for b in range(1, bound + 1) for a in range(0, b + 1)}
    return sorted(s)


GRID = _fracs()


def _pay(M, p, q):
    P, Q = [p, 1 - p], [q, 1 - q]
    return sum(P[i] * Q[j] * M[i][j] for i in range(2) for j in range(2))


def _is_eq(A, B, p, q):
    u, v = _pay(A, p, q), _pay(B, p, q)
    return all(_pay(A, Fraction(x), q) <= u for x in (0, 1)) and all(_pay(B, p, Fraction(y)) <= v for y in (0, 1))


def _allowed(vals, indiff):
    """Values allowed for one player: pure, or making the opponent indifferent (unless the opponent always is)."""
    always = all(indiff(x) for x in (Fraction(0), Fraction(1), Fraction(1, 2)))
    return [x for x in vals if x in (0, 1) or (not always and indiff(x))]


def nash_2x2(A, B):
    col_indiff = lambda p: _pay(B, p, Fraction(1)) == _pay(B, p, Fraction(0))
    row_indiff = lambda q: _pay(A, Fraction(1), q) == _pay(A, Fraction(0), q)
    ps, qs = _allowed(GRID, col_indiff), _allowed(GRID, row_indiff)
    return [[float(p), float(q)] for p in ps for q in qs if _is_eq(A, B, p, q)]


def check(ref):
    rng = random.Random(77)
    fails = []
    for _ in range(300):
        A = [[rng.randint(-9, 9) for _ in range(2)] for _ in range(2)]
        B = [[rng.randint(-9, 9) for _ in range(2)] for _ in range(2)]
        nondeg = all(A[0][j] != A[1][j] for j in range(2)) and all(B[i][0] != B[i][1] for i in range(2))
        eqs = ref["nash_2x2"](A, B)
        if nondeg and len(eqs) not in (1, 3):
            fails.append(f"nondegenerate game {A}, {B} has {len(eqs)} equilibria")
        for p, q in eqs:
            if not _is_eq(A, B, Fraction(p).limit_denominator(1000), Fraction(q).limit_denominator(1000)):
                fails.append(f"{[p, q]} is not an equilibrium of {A}, {B}")
    return fails
