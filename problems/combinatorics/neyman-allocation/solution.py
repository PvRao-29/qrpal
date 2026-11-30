"""Allocation problems with a checkable optimum: AM-GM, Cauchy-Schwarz and convex marginal analysis.

1. Largest product of `parts` positive integers summing to `total`. If two parts differ by 2 or more, moving 1 from
   the larger (a) to the smaller (b) changes the product by a factor (a-1)(b+1)/(ab) > 1. So at the optimum all parts
   are q or q + 1 with q = total // parts: q^(parts - r) (q + 1)^r, r = total % parts (integer AM-GM).

2. Minimise sum c_i / x_i over x_i > 0 with sum x_i = B and x_i <= u_i. Without caps, Cauchy-Schwarz gives
   (sum sqrt c_i)^2 = (sum sqrt(c_i / x_i) sqrt(x_i))^2 <= (sum c_i / x_i)(sum x_i), so the minimum is
   (sum sqrt c_i)^2 / B at x_i proportional to sqrt c_i (Neyman allocation). With caps, the KKT conditions give
   x_i = min(u_i, t sqrt c_i) for one t > 0 (equal marginal value c_i / x_i^2 = 1/t^2 for every uncapped stratum,
   and a larger one for capped strata). Sort by u_i / sqrt c_i: strata whose ratio is below t are capped. Walk the
   sorted list, keeping the capped budget and the sqrt-sum of the rest, and find the t where the totals match.
   Infeasible (None) if sum u_i < B.

3. Integer x_i >= 1 with sum x_i = B. The objective is separable and convex in each x_i: the gain of the x-th unit for
   stratum i is c_i / (x (x - 1)), decreasing in x. So the optimum takes the B - n largest gains (marginal analysis /
   greedy is exact). Find the threshold gain lam by bisection on the count of gains above it (each stratum's count is
   a square root), take all gains above lam, and fill the remaining units at the threshold (ties do not change the
   value). Then evaluate the objective. None if B < n.

Time O(1) big-integer powers for (1), O(n log n) for (2), O(n * 200) for the bisection in (3); space O(n).
"""
import math


def split_max_product(total, parts):
    if parts < 1 or parts > total:
        return None
    q, r = divmod(total, parts)
    return q ** (parts - r) * (q + 1) ** r


def min_cost_capped(costs, budget, caps):
    if sum(caps) < budget:
        return None
    n = len(costs)
    s = [math.sqrt(c) for c in costs]
    order = sorted(range(n), key=lambda i: caps[i] / s[i])
    capped_budget, free_sqrt = 0.0, math.fsum(s)
    t = None
    for idx, i in enumerate(order):
        # suppose strata order[:idx] are capped and the rest are not: t = (B - capped) / free_sqrt
        cand = (budget - capped_budget) / free_sqrt if free_sqrt > 0 else math.inf
        if cand <= caps[i] / s[i]:
            t = cand
            break
        capped_budget += caps[i]
        free_sqrt -= s[i]
    x = [0.0] * n
    if t is None:                                   # every stratum at its cap (sum of caps == budget)
        x = [float(u) for u in caps]
    else:
        for i in range(n):
            x[i] = float(min(caps[i], t * s[i]))
    value = math.fsum(c / xi for c, xi in zip(costs, x))
    return [value, x]


def _count_above(c, lam):
    """Number of units x >= 2 with c / (x (x - 1)) > lam."""
    if lam <= 0:
        return math.inf
    lim = c / lam                                   # x (x - 1) < lim
    x = int((1 + math.sqrt(1 + 4 * lim)) / 2)
    while x * (x - 1) >= lim and x > 1:
        x -= 1
    while (x + 1) * x < lim:
        x += 1
    return x - 1                                    # units 2..x


def min_cost_integer(costs, budget):
    n = len(costs)
    if budget < n:
        return None
    extra = budget - n
    if extra == 0:
        return math.fsum(costs)
    lo, hi = 0.0, max(costs) / 2.0                  # every gain is at most c / 2
    for _ in range(200):
        mid = (lo + hi) / 2
        if sum(_count_above(c, mid) for c in costs) > extra:
            lo = mid
        else:
            hi = mid
    xs = [1 + _count_above(c, hi) for c in costs]   # all gains strictly above hi: at most `extra` units
    left = extra - (sum(xs) - n)
    # the remaining units all have gain in (lo, hi]: essentially hi; give them to the strata whose next gain is largest
    nxt = sorted(range(n), key=lambda i: -costs[i] / (xs[i] * (xs[i] + 1)))
    for i in nxt[:left]:
        xs[i] += 1
    return math.fsum(c / x for c, x in zip(costs, xs))
