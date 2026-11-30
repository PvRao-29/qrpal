"""Independent oracle for the allocation problems.

- split_max_product: a dynamic programme best[k][s] = max_x x * best[k-1][s-x] over all compositions, total <= 150;
  for two parts at any total, a scan over the first part.
- min_cost_capped: the multiplier found by bisection instead of sorting: f(t) = sum_i min(u_i, t sqrt(c_i)) is
  continuous and increasing, so bisect f(t) = B (300 halvings of a bracket), then x_i = min(u_i, t sqrt(c_i)).
- min_cost_integer: brute force over all compositions for budget - n <= 10 and n <= 6; the one-unit-at-a-time greedy
  with a heap of exact rational marginal gains for budgets up to 2 * 10^5; for huge budgets where every stratum gets at
  least 10^5 units, the continuous Cauchy-Schwarz optimum (sum sqrt c_i)^2 / B, which the integer optimum exceeds by
  a relative amount below 1 / min(x_i)^2 <= 1e-10.
check(): the capped allocation is feasible, and random feasible perturbations of it never lower the objective.
"""
import heapq
import itertools
import math
import random
from fractions import Fraction


def split_max_product(total, parts):
    if parts < 1 or parts > total:
        return None
    if parts == 2:
        return max(x * (total - x) for x in range(1, total))
    if total > 150:
        return None
    best = [[0] * (total + 1) for _ in range(parts + 1)]
    best[0][0] = 1
    for k in range(1, parts + 1):
        for s in range(k, total + 1):
            best[k][s] = max(x * best[k - 1][s - x] for x in range(1, s - k + 2))
    return best[parts][total]


def min_cost_capped(costs, budget, caps):
    if sum(caps) < budget:
        return None
    s = [math.sqrt(c) for c in costs]
    f = lambda t: math.fsum(min(u, t * r) for u, r in zip(caps, s))
    lo, hi = 0.0, 1.0
    while f(hi) < budget and hi < 1e300:
        hi *= 2
    for _ in range(300):
        mid = (lo + hi) / 2
        if f(mid) < budget:
            lo = mid
        else:
            hi = mid
    x = [min(u, hi * r) for u, r in zip(caps, s)]
    return [math.fsum(c / xi for c, xi in zip(costs, x)), x]


def min_cost_integer(costs, budget):
    n = len(costs)
    if budget < n:
        return None
    extra = budget - n
    if extra <= 10 and n <= 6:
        best = None
        for add in itertools.product(range(extra + 1), repeat=n):
            if sum(add) == extra:
                v = sum(Fraction(c, 1 + a) for c, a in zip(costs, add))
                best = v if best is None or v < best else best
        return float(best)
    if budget <= 2 * 10 ** 5:
        xs = [1] * n
        heap = [(-Fraction(c, 2), i) for i, c in enumerate(costs)]       # gain of the 2nd unit: c/(1*2)
        heapq.heapify(heap)
        for _ in range(extra):
            g, i = heapq.heappop(heap)
            xs[i] += 1
            heapq.heappush(heap, (-Fraction(costs[i], xs[i] * (xs[i] + 1)), i))
        return math.fsum(c / x for c, x in zip(costs, xs))
    S = math.fsum(math.sqrt(c) for c in costs)
    if min(budget * math.sqrt(c) / S for c in costs) >= 1e5:
        return S * S / budget
    return None


def covers(t):
    a = t["args"]
    if t["call"] == "split_max_product":
        return a[1] < 1 or a[1] > a[0] or a[1] == 2 or a[0] <= 150
    if t["call"] == "min_cost_integer":
        costs, B = a
        if B < len(costs) or B <= 2 * 10 ** 5 or (B - len(costs) <= 10 and len(costs) <= 6):
            return True
        S = math.fsum(math.sqrt(c) for c in costs)
        return min(B * math.sqrt(c) / S for c in costs) >= 1e5
    return True


def check(ref):
    rng = random.Random(3)
    fails = []
    for trial in range(30):
        n = rng.randint(2, 8)
        costs = [rng.uniform(0.1, 10) for _ in range(n)]
        caps = [rng.uniform(0.5, 5) for _ in range(n)]
        B = sum(caps) * rng.uniform(0.2, 0.99)
        val, x = ref["min_cost_capped"](costs, B, caps)
        if abs(sum(x) - B) > 1e-9 * B or any(xi > u * (1 + 1e-12) or xi <= 0 for xi, u in zip(x, caps)):
            fails.append(f"capped allocation infeasible on trial {trial}")
            continue
        for _ in range(50):
            i, j = rng.sample(range(n), 2)
            d = rng.uniform(-1, 1) * min(x[i], x[j]) * 0.3
            y = list(x)
            y[i] += d
            y[j] -= d
            if y[i] <= 0 or y[j] <= 0 or y[i] > caps[i] or y[j] > caps[j]:
                continue
            if sum(c / v for c, v in zip(costs, y)) < val * (1 - 1e-12):
                fails.append(f"a feasible perturbation beats the capped optimum on trial {trial}")
                break
    return fails
