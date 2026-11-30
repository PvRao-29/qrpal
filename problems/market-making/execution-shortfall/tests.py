import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}
F2 = {"tag": "Follow-up 2", "rtol": 1e-9, "atol": 1e-9}


def _curves(rng, n):
    impact = sorted((rng.randint(0, 40) for _ in range(n)), reverse=True)     # falls with duration
    alpha = sorted(rng.randint(0, 40) for _ in range(n))                      # rises with duration
    return impact, alpha


def _buckets(rng, n):
    beta, c = rng.uniform(0.3, 0.9), rng.uniform(1e-5, 1e-3)
    sizes = sorted(round(math.exp(rng.uniform(-3, 4)), 3) for _ in range(n))
    impacts = [round(c * s ** beta * math.exp(rng.gauss(0, 0.15)), 8) for s in sizes]
    return sizes, impacts


def tests():
    rng = random.Random(107)
    t = [
        fn("Duration: a = 100, b = 4", "optimal_duration", 100, 4, expected=5.0, **T),
        fn("Shortfall: a = 100, b = 4", "min_shortfall", 100, 4, expected=40.0, **T),
        fn("Alpha decays faster: trade faster", "optimal_duration", 100, 25, expected=2.0, **T),
        fn("Small numbers", "min_shortfall", 0.5, 0.02, expected=0.2, **T),
    ]
    for i in range(2):
        t.append(fn(f"Random duration #{i + 1}", "optimal_duration", round(rng.uniform(0.1, 500), 3), round(rng.uniform(0.01, 50), 3), hidden=True, **T))
    for i in range(2):
        t.append(fn(f"Random shortfall #{i + 1}", "min_shortfall", round(rng.uniform(0.1, 500), 3), round(rng.uniform(0.01, 50), 3), hidden=True, **T))
    t += [
        fn("Nine candidate durations", "best_duration", [10, 9, 8, 6, 5, 4, 2, 1, 1], [1, 2, 3, 4, 5, 6, 7, 8, 9], expected=7, tag="Follow-up 1"),
        fn("A single candidate", "best_duration", [5], [3], expected=1, tag="Follow-up 1"),
        fn("Every duration ties", "best_duration", [4, 3, 2, 1], [1, 2, 3, 4], expected=1, tag="Follow-up 1"),
        fn("Slowest is best", "best_duration", [9, 5, 2], [0, 1, 2], expected=3, tag="Follow-up 1"),
    ]
    for i in range(2):
        impact, alpha = _curves(rng, rng.randint(8, 20))
        t.append(fn(f"Random curves #{i + 1}", "best_duration", impact, alpha, hidden=True, tag="Follow-up 1"))
    t += [
        fn("A perfect square-root law", "impact_exponent", [1, 4, 16, 64], [3, 6, 12, 24], expected=0.5, **F2),
        fn("Two points", "impact_exponent", [0.05, 20], [0.00001, 0.00025], expected=math.log(25) / math.log(400), **F2),
        fn("Three points", "impact_exponent", [0.05, 0.75, 20], [0.00001, 0.00009, 0.00025], expected=0.5293357563378973, **F2),
        fn("All sizes equal: slope undefined", "impact_exponent", [5, 5, 5], [1, 2, 3], expected=None, tag="Follow-up 2"),
    ]
    for i in range(2):
        sizes, impacts = _buckets(rng, rng.randint(6, 15))
        t.append(fn(f"Random impact curve #{i + 1}", "impact_exponent", sizes, impacts, hidden=True, **F2))
    return t
