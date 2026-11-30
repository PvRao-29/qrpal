"""Independent oracle for the transfer coefficient problem.

TC and IR in exact Fractions (decimal square roots). The long-only active portfolio is found without the
breakpoint scan: for books of up to 14 names every subset S of names at their bound w_i = -b_i is tried; for each,
the stationarity condition and sum w = 0 give mu in closed form, and the subset is accepted when the KKT conditions
hold exactly (free names above their bounds, bound names with a non-negative multiplier). The objective is strictly
concave, so exactly one subset passes. Larger books use bisection on mu in 50-digit decimals.
check() tests on the reference that IR = TC * sqrt(sum a^2 / s^2), and that the long-only weights are feasible and
beat random feasible perturbations on the objective.
"""
import itertools
from decimal import Decimal as D, localcontext
from fractions import Fraction


def _F(x):
    return Fraction(repr(float(x)))


def _sqrt(q):
    with localcontext() as c:
        c.prec = 50
        return (D(q.numerator) / D(q.denominator)).sqrt()


def ex_ante_ir(alphas, vols, weights):
    w, a, s = [_F(x) for x in weights], [_F(x) for x in alphas], [_F(x) for x in vols]
    var = sum((x * y) ** 2 for x, y in zip(w, s))
    if var == 0:
        return None
    num = sum(x * y for x, y in zip(w, a))
    return float((D(num.numerator) / D(num.denominator)) / _sqrt(var))


def transfer_coefficient(alphas, vols, weights):
    w, a, s = [_F(x) for x in weights], [_F(x) for x in alphas], [_F(x) for x in vols]
    var = sum((x * y) ** 2 for x, y in zip(w, s))
    best = sum((x / y) ** 2 for x, y in zip(a, s))
    if var == 0 or best == 0:
        return None
    num = sum(x * y for x, y in zip(w, a))
    return float((D(num.numerator) / D(num.denominator)) / (_sqrt(var) * _sqrt(best)))


def long_only_active(alphas, vols, bench, risk_aversion):
    a, s, b = [_F(x) for x in alphas], [_F(x) for x in vols], [_F(x) for x in bench]
    g = _F(risk_aversion)
    n = len(a)
    c = [1 / (g * x * x) for x in s]
    if sum(b) == 0:
        return [0.0] * n
    if n <= 14:
        for r in range(n):
            for S in itertools.combinations(range(n), r):
                free = [i for i in range(n) if i not in S]
                mu = (sum(c[i] * a[i] for i in free) - sum(b[i] for i in S)) / sum(c[i] for i in free)
                w = [-b[i] if i in S else c[i] * (a[i] - mu) for i in range(n)]
                if all(w[i] >= -b[i] for i in free) and all(c[i] * (a[i] - mu) <= -b[i] for i in S):
                    return [float(x) for x in w]
        raise RuntimeError("no KKT point found")
    with localcontext() as ctx:
        ctx.prec = 50
        dec = lambda q: D(q.numerator) / D(q.denominator)
        A, B, C = [dec(x) for x in a], [dec(x) for x in b], [dec(x) for x in c]
        total = lambda mu: sum(max(ci * (ai - mu), -bi) for ai, bi, ci in zip(A, B, C))
        lo, hi = min(A) - 10, max(ai + bi / ci for ai, bi, ci in zip(A, B, C)) + 1
        for _ in range(400):
            mid = (lo + hi) / 2
            if total(mid) > 0:
                lo = mid
            else:
                hi = mid
        mu = (lo + hi) / 2
        return [float(max(ci * (ai - mu), -bi)) for ai, bi, ci in zip(A, B, C)]


def check(ref):
    import math
    import random
    rng = random.Random(31)
    fails = []
    for trial in range(25):
        n = rng.randint(2, 30)
        s = [rng.uniform(0.1, 0.5) for _ in range(n)]
        a = [0.05 * x * rng.gauss(0, 1) for x in s]
        w = [rng.gauss(0, 0.02) for _ in range(n)]
        ir, tc = ref["ex_ante_ir"](a, s, w), ref["transfer_coefficient"](a, s, w)
        if abs(ir - tc * math.sqrt(sum((x / y) ** 2 for x, y in zip(a, s)))) > 1e-12 * max(1, abs(ir)):
            fails.append(f"IR != TC * IR* (trial {trial})")
        b = [rng.uniform(0, 0.1) for _ in range(n)]
        g = rng.uniform(1, 50)
        h = ref["long_only_active"](a, s, b, g)
        if abs(sum(h)) > 1e-12 or any(x < -y - 1e-15 for x, y in zip(h, b)):
            fails.append(f"long_only_active is infeasible (trial {trial})")
        obj = lambda v: sum(x * y for x, y in zip(v, a)) - g / 2 * sum((x * y) ** 2 for x, y in zip(v, s))
        for _ in range(30):
            i, j = rng.sample(range(n), 2)
            eps = rng.uniform(-1e-3, 1e-3)
            v = list(h)
            v[i] += eps
            v[j] -= eps
            if v[i] >= -b[i] and v[j] >= -b[j] and obj(v) > obj(h) + 1e-15:
                fails.append(f"a feasible pairwise trade improves the long-only objective (trial {trial})")
                break
    return fails
