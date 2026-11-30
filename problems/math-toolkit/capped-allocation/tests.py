import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up"}


def _case(rng, n, frac):
    """Random strategies whose caps are a mix of tight and loose, with the budget a fraction of total capacity."""
    a = [round(rng.uniform(0.3, 5), 2) for _ in range(n)]
    caps = [round(rng.choice([rng.uniform(0.1, 2), rng.uniform(1, 10), rng.uniform(5, 60)]), 2) for _ in range(n)]
    return a, caps, round(frac * sum(caps), 3)


def _ladder(n):
    """Caps that bind one after another: a single clamp-and-redistribute pass is never enough."""
    a = [1.0 + 0.25 * (i % 4) for i in range(n)]
    caps = [0.5 * (i + 1) * v * v for i, v in enumerate(a)]
    return a, caps, round(0.8 * sum(caps), 3)


def tests():
    rng = random.Random(114)
    t = [
        fn("No cap binds", "allocate", [3, 2, 1], [10, 10, 10], 7, expected=[4.5, 2.0, 0.5], **T),
        fn("One cap binds", "allocate", [3, 2, 1], [1, 10, 10], 9, expected=[1.0, 6.4, 1.6], **T),
        fn("A second cap binds after redistribution", "allocate", [3, 2, 1], [1, 3, 10], 9, expected=[1.0, 3.0, 5.0], **T),
        fn("Everything full", "allocate", [1, 2], [3, 4], 7, expected=[3.0, 4.0], **T),
        fn("More budget than capacity", "allocate", [1, 2], [3, 4], 7.5, expected=None),
        fn("Nothing to deploy", "allocate", [1, 2], [3, 4], 0, expected=[0.0, 0.0], **T),
        fn("A closed strategy", "allocate", [5, 1, 1], [0, 4, 4], 2, expected=[0.0, 1.0, 1.0], **T),
        fn("The best strategy does not take everything", "allocate", [4, 3], [10, 10], 5, expected=[3.2, 1.8], **T),
        fn("Caps given in no particular order", "allocate", [1, 3, 2, 1], [10, 1, 3, 0.5], 9,
           expected=[4.5, 1.0, 3.0, 0.5], **T),
    ]
    for i, (n, frac) in enumerate([(4, 0.5), (6, 0.8), (12, 0.93), (30, 0.6)]):
        a, caps, budget = _case(rng, n, frac)
        t.append(fn(f"Random strategies #{i + 1}", "allocate", a, caps, budget, hidden=True, **T))
    a, caps, budget = _ladder(12)
    t.append(fn("Caps that bind one after another", "allocate", a, caps, budget, hidden=True, **T))
    a, caps, budget = _ladder(2000)
    t.append(fn("Two thousand strategies", "allocate", a, caps, budget, hidden=True, **T))
    t.append(fn("Hidden: over capacity", "allocate", [2, 2, 2], [1, 1, 1], 3.01, hidden=True))

    t += [
        fn("Follow-up: no cap binds", "marginal_value", [3, 2, 1], [10, 10, 10], 7, expected=math.sqrt(0.5), **T, **F),
        fn("Follow-up: two caps bind", "marginal_value", [3, 2, 1], [1, 3, 10], 9, expected=1 / (2 * math.sqrt(5)), **T, **F),
        fn("Follow-up: everything full", "marginal_value", [1, 2], [3, 4], 7, expected=None, **F),
        fn("Follow-up: nothing deployed", "marginal_value", [1, 2], [3, 4], 0, expected=None, **F),
    ]
    for i, (n, frac) in enumerate([(5, 0.4), (9, 0.85), (40, 0.7)]):
        a, caps, budget = _case(rng, n, frac)
        t.append(fn(f"Follow-up: random strategies #{i + 1}", "marginal_value", a, caps, budget, hidden=True, **T, **F))
    a, caps, budget = _ladder(12)
    t.append(fn("Follow-up: caps that bind one after another", "marginal_value", a, caps, budget, hidden=True, **T, **F))
    return t


def scale(n):
    rng = random.Random(n)
    a, caps, budget = _case(rng, n, 0.6)
    return fn(f"n={n}", "allocate", a, caps, budget)


SCALE = {"sizes": [1000, 2000, 4000, 8000, 16000, 32000], "label": "n = number of strategies", "per_op": False}
