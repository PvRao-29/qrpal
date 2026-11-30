"""Independent oracle for counting-outcomes, in exact fractions.

- prob_sum: enumerate every ordered pair of faces;
- prob_at_least_one: one minus the probability that all n trials fail, a product of exact factors (n = 0 is the
  empty product);
- prob_union / prob_union3: reconstruct the atoms of the Venn diagram (each region "in exactly these events") by
  Mobius inversion of the given intersection probabilities, check they are non-negative, and add up the atoms
  inside the union;
- prob_neither_bounds: a linear program over the four atoms (A and B, A only, B only, neither) with
  P(A), P(B) fixed and every atom >= 0. Its feasible set is a segment; enumerate the segment's vertices (where
  some atom is zero) and take the extreme values of P(neither) there.
"""
from fractions import Fraction as F
from itertools import combinations


def prob_sum(sides, total):
    hits = sum(1 for a in range(1, sides + 1) for b in range(1, sides + 1) if a + b == total)
    return float(F(hits, sides * sides))


def prob_at_least_one(p, n):
    none = F(1)
    for _ in range(n):
        none *= 1 - F(p)
    return float(1 - none) if n else 0.0


def _union(inter):
    """inter maps a frozenset of event indices to P(all of them); returns P(union) from the atoms."""
    k = max(len(s) for s in inter)
    events = range(k)
    total = F(0)
    for r in range(1, k + 1):
        for S in combinations(events, r):
            S = frozenset(S)
            # atom: in every event of S and in none of the others, by inclusion-exclusion over supersets
            atom = sum((-1) ** (len(T) - len(S)) * inter[frozenset(T)]
                       for m in range(len(S), k + 1) for T in combinations(events, m) if S <= frozenset(T))
            assert atom >= -F(1, 10 ** 12), "inconsistent inputs"
            total += atom
    return float(total)


def prob_union(pa, pb, pab):
    return _union({frozenset([0]): F(pa), frozenset([1]): F(pb), frozenset([0, 1]): F(pab)})


def prob_union3(singles, pairs, triple):
    inter = {frozenset([i]): F(v) for i, v in enumerate(singles)}
    for (i, j), v in zip(((0, 1), (0, 2), (1, 2)), pairs):
        inter[frozenset([i, j])] = F(v)
    inter[frozenset([0, 1, 2])] = F(triple)
    return _union(inter)


def prob_neither_bounds(pa, pb):
    pa, pb = F(pa), F(pb)
    # atoms as functions of t = P(A and B): A only = pa - t, B only = pb - t, neither = 1 - pa - pb + t
    atoms = [(F(0), F(1)), (pa, F(-1)), (pb, F(-1)), (1 - pa - pb, F(1))]      # (constant, slope in t)
    vertices = [-c / s for c, s in atoms]                                       # where each atom is zero
    feasible = [t for t in vertices if all(c + s * t >= 0 for c, s in atoms)]
    neither = [1 - pa - pb + t for t in feasible]
    return [float(min(neither)), float(max(neither))]
