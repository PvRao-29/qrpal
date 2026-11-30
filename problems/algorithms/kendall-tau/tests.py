import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
F = {"tag": "Follow-up"}


def _by_pairs(x, y):
    """The O(n^2) definition of tau-b (equal to tau when nothing is tied). Independent of the reference."""
    n = len(x)
    s = tied_x = tied_y = 0
    for i in range(n):
        xi, yi = x[i], y[i]
        for j in range(i + 1, n):
            dx, dy = xi - x[j], yi - y[j]
            if dx == 0:
                tied_x += 1
            if dy == 0:
                tied_y += 1
            if dx * dy > 0:
                s += 1
            elif dx * dy < 0:
                s -= 1
    n0 = n * (n - 1) // 2
    denom = math.sqrt((n0 - tied_x) * (n0 - tied_y))
    return s / denom if denom else None


def _signal(rng, n, strength):
    """Distinct signal values and distinct forward returns, linked through a noisy score (no ties anywhere)."""
    x = [v / 1000 for v in rng.sample(range(-50 * n, 50 * n), n)]
    score = [strength * 20 * a / n + rng.gauss(0, 1) for a in x]            # 20 a / n lies in [-1, 1]
    order = sorted(range(n), key=score.__getitem__)
    levels = sorted(rng.sample(range(-50 * n, 50 * n), n))
    y = [0.0] * n
    for rank, i in enumerate(order):
        y[i] = levels[rank] / 10000
    return x, y


def _bucketed(rng, n, x_levels, y_levels, strength):
    """A signal bucketed into a few levels and returns rounded to a coarse grid: ties in both."""
    x = [rng.randint(0, x_levels - 1) for _ in range(n)]
    y = [min(y_levels - 1, max(0, round(strength * v * y_levels / x_levels + rng.gauss(0, y_levels / 4)))) for v in x]
    return x, y


def tests():
    rng = random.Random(1313)
    heavy = []    # the large timing tests go last, so a slow solution still gets a verdict on the rest
    t = [
        fn("Statement example", "kendall_tau", [1, 2, 3, 4, 5], [3, 1, 2, 5, 4], expected=0.4, **T),
        fn("Same order", "kendall_tau", [0.1, 0.5, 0.2, 0.9], [10.0, 30.0, 20.0, 40.0], expected=1.0, **T),
        fn("Opposite order", "kendall_tau", [1, 2, 3, 4], [8, 6, 4, 2], expected=-1.0, **T),
        fn("Only the order matters: y = x^3", "kendall_tau", [-2.0, 0.5, 3.0, -1.0, 1.5],
           [-8.0, 0.125, 27.0, -1.0, 3.375], expected=1.0, **T),
        fn("Two points", "kendall_tau", [1.0, 2.0], [5.0, 4.0], expected=-1.0, **T),
        fn("One point", "kendall_tau", [1.0], [2.0], expected=None),
        fn("Two swapped neighbours", "kendall_tau", [1, 2, 3, 4], [2, 1, 4, 3], expected=1 / 3, **T),
    ]
    for i, (n, strength) in enumerate([(60, 2.0), (1500, 0.3)]):
        x, y = _signal(rng, n, strength)
        t.append(fn(f"Random signal #{i + 1}", "kendall_tau", x, y, expected=_by_pairs(x, y), hidden=True, **T))
    x, y = _signal(rng, 400, 0.0)
    t.append(fn("Pure noise", "kendall_tau", x, y, expected=_by_pairs(x, y), hidden=True, **T))
    x, y = _signal(rng, 100000, 0.1)
    heavy.append(fn("100,000 observations (needs O(n log n))", "kendall_tau", x, y, hidden=True, **T))

    t += [
        fn("Follow-up: statement example", "kendall_tau_b", [1, 1, 2, 3], [1, 2, 2, 3], expected=0.8, **F, **T),
        fn("Follow-up: ties in both variables", "kendall_tau_b", [12, 2, 1, 12, 2], [1, 4, 7, 1, 0],
           expected=-4 / math.sqrt(72), **F, **T),
        fn("Follow-up: without ties it is plain tau", "kendall_tau_b", [1, 2, 3, 4, 5], [3, 1, 2, 5, 4], expected=0.4,
           **F, **T),
        fn("Follow-up: a buy/sell flag against returns", "kendall_tau_b", [1, 1, 0, 0, 1, 0],
           [0.5, 0.2, -0.1, 0.3, 0.4, -0.2], expected=7 / math.sqrt(135), **F, **T),
        fn("Follow-up: identical sequences with ties", "kendall_tau_b", [1, 1, 2, 2, 3], [1, 1, 2, 2, 3], expected=1.0,
           **F, **T),
        fn("Follow-up: a constant variable", "kendall_tau_b", [1, 2, 3], [5, 5, 5], expected=None, **F),
        fn("Follow-up: one point", "kendall_tau_b", [1], [1], expected=None, **F),
    ]
    for i, (n, xl, yl, strength) in enumerate([(80, 3, 5, 1.0), (1200, 10, 40, 0.3), (1500, 2, 3, 0.5)]):
        x, y = _bucketed(rng, n, xl, yl, strength)
        t.append(fn(f"Follow-up: random bucketed signal #{i + 1}", "kendall_tau_b", x, y, expected=_by_pairs(x, y),
                    hidden=True, **F, **T))
    x, y = _bucketed(rng, 100000, 50, 2000, 0.2)
    heavy.append(fn("Follow-up: 100,000 observations with ties (needs O(n log n))", "kendall_tau_b", x, y, hidden=True,
                **F, **T))
    return t + heavy


def scale(n):
    rng = random.Random(n)
    x, y = _signal(rng, n, 0.3)
    return fn(f"n={n}", "kendall_tau", x, y)


# max_single: the profiler stops growing n once a single run takes this many seconds, so a solution in a worse
# complexity class is cut off after a few sizes instead of running into the time limit.
SCALE = {"sizes": [500, 1000, 2000, 4000, 8000, 16000, 32000, 64000], "label": "n = len(x)",
         "per_op": False, "max_single": 0.25}
