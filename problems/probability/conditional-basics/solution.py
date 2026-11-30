"""Conditioning on "at least one", and on a face you happen to see.

Conditional probability is P(A | B) = P(A and B) / P(B): keep only the outcomes in B and renormalise.

Coins. "All heads" is contained in "at least one head", so

    P(all heads | at least one head) = P(all heads) / P(at least one head) = p^n / (1 - (1 - p)^n),

which is 1 / (2^n - 1) for fair coins. If p = 0 the condition cannot happen and there is nothing to return.

Cards. A random card shown on a random face is the same as picking one of the 2 * (number of cards) faces
uniformly. Faces showing A: two on every A/A card and one on every mixed card. The hidden face is also A
exactly when the visible face belongs to an A/A card:

    P(other side is A | you see A) = 2 * both_a / (2 * both_a + mixed).

Time O(1), space O(1).
"""
import math
from typing import Optional


def prob_all_heads_given_one(n: int) -> float:
    return 1.0 / (2 ** n - 1)


def prob_all_given_at_least_one(n: int, p: float) -> Optional[float]:
    if p <= 0.0:
        return None                       # "at least one head" has probability zero
    # the denominator 1 - (1 - p)^n via expm1/log1p, so that a tiny p does not cancel away its digits
    at_least_one = 1.0 if p >= 1.0 else -math.expm1(n * math.log1p(-p))
    return p ** n / at_least_one


def prob_other_side_a(both_a: int, mixed: int, both_b: int) -> Optional[float]:
    a_faces = 2 * both_a + mixed
    if a_faces == 0:
        return None                       # an A face can never be showing
    return 2 * both_a / a_faces
