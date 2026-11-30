import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-300}


def tests():
    rng = random.Random(4512)
    t = [
        # outcomes 3..7 cover 1/2: (120 + 210 + 252 + 210 + 120) / 1024
        fn("Ten fair flips", "wald_coverage", 10, 0.5, 1.96, expected=912 / 1024, **T),
        fn("One trial never covers", "wald_coverage", 1, 0.3, 1.96, expected=0.0, **T),
        fn("Two trials at one half", "wald_coverage", 2, 0.5, 1.96, expected=0.5, **T),
        fn("A hundred trials at 5%", "wald_coverage", 100, 0.05, 1.96, **T),
        fn("A thousand trials, z = 2", "wald_coverage", 1000, 0.3, 2.0, **T),
        # n p = 1e-4: only the outcomes 1, 2, 3 cover, so the coverage is about P(X = 1) = 1e-4
        fn("Collapse near zero", "wald_coverage", 100000, 1e-9, 1.96, **T),
        fn("Near one, fifty thousand trials", "wald_coverage", 50000, 0.999, 1.645, **T),
        fn("Worst case, ten trials, p in [0.1, 0.9]", "worst_wald_coverage", 10, 1.96, 0.1, 0.9, **T),
        fn("Worst case, a hundred trials", "worst_wald_coverage", 100, 1.96, 0.01, 0.99, **T),
        fn("Worst case away from the edges", "worst_wald_coverage", 400, 1.96, 0.3, 0.7, **T),
    ]
    for i in range(4):
        n = rng.choice([15, 80, 600, 20000])
        p = round(rng.uniform(0.001, 0.999), 6)
        t.append(fn(f"Coverage, hidden #{i + 1}", "wald_coverage", n, p, rng.choice([1.645, 1.96, 2.576]), hidden=True, **T))
    for i in range(3):
        n = rng.choice([25, 150, 300])
        lo = round(rng.uniform(0.01, 0.3), 3)
        t.append(fn(f"Worst case, hidden #{i + 1}", "worst_wald_coverage", n, rng.choice([1.645, 1.96]), lo,
                    round(rng.uniform(lo + 0.1, 0.99), 3), hidden=True, **T))
    t.append(fn("Worst case, a thousand trials, hidden", "worst_wald_coverage", 1000, 1.96, 0.02, 0.98, hidden=True, **T))
    t.append(fn("Coverage near one, hidden", "wald_coverage", 100000, 0.9999999, 1.96, hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        # outcomes 2..8: (45 + 120 + 210 + 252 + 210 + 120 + 45) / 1024
        fn("Follow-up: score, ten fair flips", "score_coverage", 10, 0.5, 1.96, expected=1002 / 1024, **F, **T),
        fn("Follow-up: score, a hundred trials at 5%", "score_coverage", 100, 0.05, 1.96, **F, **T),
        fn("Follow-up: score near zero", "score_coverage", 100000, 1e-9, 1.96, **F, **T),
        fn("Follow-up: score, one trial", "score_coverage", 1, 0.3, 1.96, expected=1.0, **F, **T),
    ]
    for i in range(3):
        n = rng.choice([12, 300, 50000])
        t.append(fn(f"Follow-up: score, hidden #{i + 1}", "score_coverage", n, round(rng.uniform(0.001, 0.999), 6),
                    1.96, hidden=True, **F, **T))
    return t
