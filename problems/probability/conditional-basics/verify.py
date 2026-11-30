"""Independent oracle for conditional-basics, in exact fractions.

- coins: enumerate all 2^n outcomes (by bitmask, each with its exact probability p^heads (1 - p)^tails), keep the
  ones where at least one coin is heads, and renormalise; for n > 16 the outcomes are grouped by their number of
  heads instead (still exact);
- cards: list every (card, face up) pair, each equally likely, keep the ones showing an A, and count those whose
  hidden face is an A.
"""
from fractions import Fraction as F
from math import comb


def prob_all_given_at_least_one(n, p):
    p = F(p)
    if p == 0:
        return None
    if n <= 16:
        yes = allh = F(0)
        for mask in range(1 << n):
            h = bin(mask).count("1")
            w = p ** h * (1 - p) ** (n - h)
            if h >= 1:
                yes += w
                if h == n:
                    allh += w
    else:
        yes = sum(comb(n, h) * p ** h * (1 - p) ** (n - h) for h in range(1, n + 1))
        allh = p ** n
    return float(allh / yes)


def prob_all_heads_given_one(n):
    return prob_all_given_at_least_one(n, 0.5)


def prob_other_side_a(both_a, mixed, both_b):
    faces = [("A", "A")] * (2 * both_a) + [("A", "B"), ("B", "A")] * mixed + [("B", "B")] * (2 * both_b)
    shown = [f for f in faces if f[0] == "A"]
    if not shown:
        return None
    return float(F(sum(1 for f in shown if f[1] == "A"), len(shown)))
