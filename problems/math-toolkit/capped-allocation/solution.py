"""Capped allocation: KKT conditions and water-filling.

Without caps, the Lagrange condition a_i / (2 sqrt(x_i)) = lam gives x_i = a_i^2 / (4 lam^2) = c * a_i^2: every
coordinate sits at the same "level" c = x_i / a_i^2, and the budget fixes c.

With caps, a coordinate either sits at the common level or is stuck at its cap with marginal value still above
lam (it would like more and cannot have it). So the optimum is

    x_i = min(cap_i, c * a_i^2)        with c chosen so that sum_i x_i = budget.

sum_i min(cap_i, c a_i^2) is increasing and piecewise linear in c, so c is unique. Coordinate i saturates when c
reaches r_i = cap_i / a_i^2. Sort by r_i and walk up: if the smallest remaining r_i is at or below the level that
the remaining budget would give the remaining coordinates, that coordinate is capped; fix it and continue.
The first coordinate that is not capped ends the walk: nobody after it is capped either.

x_i = 0 never happens for budget > 0 and cap_i > 0, because the marginal value of the first unit is infinite.

marginal_value: lam = 1 / (2 sqrt(c)), the common marginal value a_i / (2 sqrt(x_i)) of the uncapped coordinates.

Time O(n log n) for the sort, space O(n).
"""
import math


def _level(a, caps, budget):
    """Returns (order, k, c): coordinates order[:k] are capped, the rest sit at level c."""
    n = len(a)
    order = sorted(range(n), key=lambda i: caps[i] / (a[i] * a[i]))
    weight_after = [0.0] * (n + 1)                  # weight_after[k] = sum of a_j^2 over order[k:]
    for k in range(n - 1, -1, -1):
        weight_after[k] = weight_after[k + 1] + a[order[k]] ** 2
    remaining = float(budget)
    for k, i in enumerate(order):
        c = remaining / weight_after[k]
        if caps[i] > c * a[i] * a[i]:
            return order, k, c
        remaining -= caps[i]
    return order, n, None


def allocate(a: list, caps: list, budget: float) -> list:
    if budget > sum(caps):
        return None
    order, k, c = _level(a, caps, budget)
    x = [0.0] * len(a)
    for i in order[:k]:
        x[i] = float(caps[i])
    for i in order[k:]:
        x[i] = c * a[i] * a[i]
    return x


def marginal_value(a: list, caps: list, budget: float) -> float:
    if budget <= 0 or budget >= sum(caps):
        return None
    order, k, c = _level(a, caps, budget)
    return 1.0 / (2.0 * math.sqrt(c))
