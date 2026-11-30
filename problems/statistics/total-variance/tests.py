import random
from fractions import Fraction
from engine.spec import fn

T = {"rtol": 1e-9}


def _exact(groups):
    """[within, between, total] in exact rational arithmetic, from the definitions (independent of solution.py)."""
    gs = [[Fraction(str(x)) for x in g] for g in groups]
    pooled = [x for g in gs for x in g]
    n = len(pooled)
    m = sum(pooled) / n
    means = [sum(g) / len(g) for g in gs]
    within = sum(sum((x - mg) ** 2 for x in g) for g, mg in zip(gs, means)) / n
    between = sum(len(g) * (mg - m) ** 2 for g, mg in zip(gs, means)) / n
    total = sum((x - m) ** 2 for x in pooled) / n
    return [float(within), float(between), float(total)]


def _groups(rng, k, lo, hi, spread):
    out = []
    for _ in range(k):
        centre, scale = rng.uniform(-spread, spread), rng.uniform(0.2, 2.0)
        out.append([round(rng.gauss(centre, scale), 2) for _ in range(rng.randint(lo, hi))])
    return out


def tests():
    rng = random.Random(4504)
    regimes = [[0.4, 1.1, -0.2, 0.7, 0.5], [-2.5, 3.0, -1.5], [0.1, 0.3]]
    t = [
        fn("Two groups, sizes 2 and 3", "variance_decomposition", [[1, 3], [5, 7, 9]], expected=[2.0, 6.0, 8.0], **T),
        fn("One group: nothing between", "variance_decomposition", [[2, 4, 4, 4, 5, 5, 7, 9]], expected=[4.0, 0.0, 4.0], **T),
        fn("Every value its own group: nothing within", "variance_decomposition", [[1], [2], [3], [6]],
           expected=[0.0, 3.5, 3.5], **T),
        fn("Same means, different spreads", "variance_decomposition", [[4, 6], [1, 9], [5, 5]],
           expected=[17 / 3, 0.0, 17 / 3], **T),
        fn("Three regimes of unequal size", "variance_decomposition", regimes, expected=_exact(regimes), **T),
    ]
    for i, (k, lo, hi, spread) in enumerate(((3, 1, 6, 3.0), (8, 2, 40, 1.0), (30, 1, 12, 0.3))):
        g = _groups(rng, k, lo, hi, spread)
        t.append(fn(f"Random groups #{i + 1}", "variance_decomposition", g, expected=_exact(g), hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: explained, two groups", "variance_explained", [[1, 3], [5, 7, 9]], expected=0.75, **F, **T),
        fn("Follow-up: explained, same means", "variance_explained", [[4, 6], [1, 9], [5, 5]], expected=0.0, **F, **T),
        fn("Follow-up: explained, singletons", "variance_explained", [[1], [2], [3], [6]], expected=1.0, **F, **T),
        fn("Follow-up: explained, no variance at all", "variance_explained", [[3, 3], [3], [3, 3, 3]], expected=None, **F),
        fn("Follow-up: two regimes, same mean", "mixture_variance", [0.5, 0.5], [0, 0], [1, 3], expected=5.0, **F, **T),
        fn("Follow-up: a rare bad regime", "mixture_variance", [0.9, 0.1], [1, -5], [1, 4], expected=5.74, **F, **T),
        fn("Follow-up: a coin flip between two constants", "mixture_variance", [0.25, 0.75], [0, 4], [0, 0],
           expected=3.0, **F, **T),
        fn("Follow-up: one component", "mixture_variance", [1.0], [2.5], [1.5], expected=2.25, **F, **T),
    ]
    for i, (k, lo, hi, spread) in enumerate(((2, 3, 30, 0.5), (12, 1, 25, 2.0))):
        g = _groups(rng, k, lo, hi, spread)
        e = _exact(g)
        t.append(fn(f"Follow-up: random explained share #{i + 1}", "variance_explained", g, expected=e[1] / e[2],
                    hidden=True, **F, **T))
    for i, k in enumerate((3, 7)):
        raw = [rng.randint(1, 20) for _ in range(k)]
        w = [x / sum(raw) for x in raw]
        t.append(fn(f"Follow-up: random mixture #{i + 1}", "mixture_variance", w,
                    [round(rng.uniform(-3, 3), 2) for _ in range(k)], [round(rng.uniform(0, 4), 2) for _ in range(k)],
                    hidden=True, **F, **T))
    return t
