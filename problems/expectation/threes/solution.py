"""Threes.

State. Dice already set aside are final and their total is sunk, so the only state is the number of dice still
in hand. Let E(n) be the expected total still to come with n dice in hand under optimal play; E(0) = 0.

Decision. After a roll, score each die (a 3 scores 0, other faces score their value) and sort the scores
v1 <= v2 <= ... <= vn. If you set aside j dice they should be the j lowest, so

    E(n) = average over rolls of   min_{1 <= j <= n} ( v1 + ... + vj + E(n - j) ).

The minimum has to be taken over every j: the best j is not found by adding one die at a time (with 3-3-3-2-2
keeping both 2s costs 4, less than E(2) = 4.39, although keeping just one of them is worse than either).

Counting. The 6^n ordered rolls are grouped into sorted rolls (multisets): a multiset with c_i copies of score
i comes up in n! / (c_0! c_1! ... ) orders. There are only C(n + 5, 5) multisets (15504 for n = 15).

E = 3, 79/18, 2261/432, 544369/93312, 504205555/80621568 for 1..5 dice. Fractions keep the comparisons in
best_keep exact.

Time O(sum over k <= n of C(k + 5, 5) * k), cached; space O(n).
"""
from fractions import Fraction
from functools import lru_cache
from itertools import combinations_with_replacement
from math import factorial

SCORES = (0, 1, 2, 4, 5, 6)                      # the scores of the six faces, in increasing order


def _score(face: int) -> int:
    return 0 if face == 3 else face


def _best(scores, values):
    """(cost, j) of the best number j of lowest dice to set aside; `scores` sorted; values[k] = E(k).
    Ties go to the smaller j (fewer dice set aside)."""
    n, kept, best = len(scores), 0, None
    for j in range(1, n + 1):
        kept += scores[j - 1]
        cost = kept + values[n - j]
        if best is None or cost < best[0]:
            best = (cost, j)
    return best


@lru_cache(maxsize=None)
def _values(n: int):
    """[E(0), ..., E(n)] as exact fractions."""
    if n == 0:
        return [Fraction(0)]
    values = _values(n - 1)
    total = Fraction(0)
    for scores in combinations_with_replacement(SCORES, n):
        orders = factorial(n)
        for s in SCORES:
            orders //= factorial(scores.count(s))
        total += orders * _best(scores, values)[0]
    return values + [total / 6 ** n]


def threes_value(dice: int) -> float:
    return float(_values(dice)[dice])


def best_keep(roll: list) -> list:
    order = sorted(roll, key=_score)
    values = _values(len(roll) - 1)               # E(0) .. E(n - 1): what each choice leaves behind
    _, j = _best([_score(f) for f in order], values)
    return sorted(order[:j])
