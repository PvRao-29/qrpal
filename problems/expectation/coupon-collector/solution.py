"""Collecting every face (the coupon collector).

All faces. With k faces already seen, a roll shows a new face with probability (n - k) / n, so the wait for the
next new face is geometric with mean n / (n - k). Adding the n stages:

    E = n/n + n/(n-1) + ... + n/1 = n * H_n.

Distinct faces in a fixed number of rolls. Face j is missed by every roll with probability (1 - 1/n)^rolls, so
by linearity over the n faces

    E[distinct] = n * (1 - (1 - 1/n)^rolls).

Unequal probabilities. Let T_i be the draw on which type i first appears; the answer is E[max_i T_i]. For a set
J of types, min_{i in J} T_i is the wait for any type in J, a geometric wait with mean 1 / P_J where
P_J = sum of probs over J. The max-min identity (inclusion-exclusion) then gives

    E[max_i T_i] = sum over non-empty J of (-1)^(|J| + 1) / P_J.

The subset sums P_J are built incrementally, so the last part is O(2^m) time and space for m types.
The first part is O(n) time; the second is O(1).
"""
import math


def expected_rolls_all_faces(n: int) -> float:
    return n * math.fsum(1.0 / k for k in range(1, n + 1))


def expected_distinct(n: int, rolls: int) -> float:
    if n == 1:
        return 1.0 if rolls > 0 else 0.0
    # n * (1 - (1 - 1/n)^rolls), written with log1p / expm1 so that large n does not lose digits
    return -n * math.expm1(rolls * math.log1p(-1.0 / n))


def expected_draws(probs: list) -> float:
    m = len(probs)
    psum = [0.0] * (1 << m)        # psum[mask] = total probability of the types in mask
    sign = [-1] * (1 << m)         # sign[mask] = (-1)^(popcount + 1)
    terms = []
    for mask in range(1, 1 << m):
        low = mask & -mask
        rest = mask ^ low
        psum[mask] = psum[rest] + probs[low.bit_length() - 1]
        sign[mask] = -sign[rest]
        terms.append(sign[mask] / psum[mask])
    return math.fsum(terms)
