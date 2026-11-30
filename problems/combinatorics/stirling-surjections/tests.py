import random
from engine.spec import fn

F = {"tag": "Follow-up", "rtol": 1e-9}


def tests():
    rng = random.Random(1511)
    t = [
        fn("Four into two groups", "stirling2", 4, 2, expected=7),
        fn("Ten into three groups", "stirling2", 10, 3, expected=9330),
        fn("Into one group", "stirling2", 6, 1, expected=1),
        fn("Into singletons", "stirling2", 6, 6, expected=1),
        fn("More groups than elements", "stirling2", 3, 5, expected=0),
        fn("Empty set", "stirling2", 0, 0, expected=1),
        fn("Onto two boxes", "surjections", 4, 2, expected=14),
        fn("Onto three boxes", "surjections", 5, 3, expected=150),        # 3^5 - 3 * 2^5 + 3
        fn("Onto more boxes than balls", "surjections", 3, 5, expected=0),
        fn("Bell 4", "bell", 4, expected=15),
        fn("Bell 10", "bell", 10, expected=115975),
        fn("Bell 0", "bell", 0, expected=1),
        fn("Two cycles of four", "stirling1", 4, 2, expected=11),
        fn("One cycle", "stirling1", 6, 1, expected=120),
        fn("All fixed points", "stirling1", 7, 7, expected=1),
        fn("Nothing", "stirling1", 0, 0, expected=1),
        fn("No cycles but some elements", "stirling1", 5, 0, expected=0),
    ]
    for i in range(2):
        n = rng.randint(30, 120)
        t.append(fn(f"Random S2 #{i + 1}", "stirling2", n, rng.randint(1, n), hidden=True))
    t.append(fn("S2 at n = 500", "stirling2", 500, 37, hidden=True))
    for i in range(2):
        n = rng.randint(30, 100)
        t.append(fn(f"Random S1 #{i + 1}", "stirling1", n, rng.randint(1, n), hidden=True))
    t.append(fn("S1 at n = 500", "stirling1", 500, 6, hidden=True))
    t.append(fn("Random surjections", "surjections", rng.randint(50, 200), rng.randint(5, 40), hidden=True))
    t.append(fn("Surjections at n = 500", "surjections", 500, 250, hidden=True))
    t.append(fn("Bell 100", "bell", 100, hidden=True))
    t.append(fn("Bell 500", "bell", 500, hidden=True))
    t += [
        fn("Follow-up: three elements", "expected_blocks", 3, expected=2.0, **F),
        fn("Follow-up: one element", "expected_blocks", 1, expected=1.0, **F),
        fn("Follow-up: empty set", "expected_blocks", 0, expected=0.0, **F),
        fn("Follow-up: four elements", "expected_blocks", 4, expected=37 / 15, **F),     # B5 / B4 - 1 = 52/15 - 1
        fn("Follow-up: random n", "expected_blocks", rng.randint(20, 150), hidden=True, **F),
        fn("Follow-up: n = 400", "expected_blocks", 400, hidden=True, **F),
    ]
    return t
