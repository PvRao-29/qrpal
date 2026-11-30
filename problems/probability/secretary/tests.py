import random
from engine.spec import fn

T = {"rtol": 1e-9}


def tests():
    rng = random.Random(47)
    t = [
        fn("Three candidates, skip one", "success_prob", 3, 2, expected=0.5, **T),
        fn("Take the first candidate", "success_prob", 10, 1, expected=0.1, **T),
        fn("Wait for the last candidate", "success_prob", 10, 10, expected=0.1, **T),
        fn("Four candidates, skip one", "success_prob", 4, 2, expected=11 / 24, **T),
        fn("A hundred candidates, skip 37", "success_prob", 100, 38, expected=0.371042778712643, **T),
        fn("Best cutoff for three", "best_cutoff", 3, expected=[2, 0.5], **T),
        fn("Two candidates: a tie, so the smaller r", "best_cutoff", 2, expected=[1, 0.5], **T),
        fn("A single candidate", "best_cutoff", 1, expected=[1, 1.0], **T),
        fn("Best cutoff for a hundred", "best_cutoff", 100, expected=[38, 0.371042778712643], **T),
        fn("Follow-up: one draw", "stopping_value", 1, expected=0.5, tag="Follow-up", **T),
        fn("Follow-up: two draws", "stopping_value", 2, expected=0.625, tag="Follow-up", **T),
        fn("Follow-up: three draws", "stopping_value", 3, expected=89 / 128, tag="Follow-up", **T),
        fn("Follow-up: thresholds for three draws", "thresholds", 3, expected=[0.625, 0.5, 0.0], tag="Follow-up", **T),
    ]
    for i in range(2):
        n = rng.randint(50, 5000)
        t.append(fn(f"Random n and r #{i + 1}", "success_prob", n, rng.randint(2, n), hidden=True, **T))
    t.append(fn("Best cutoff, hidden n", "best_cutoff", 777, hidden=True, **T))
    t.append(fn("Follow-up: hidden number of draws", "stopping_value", rng.randint(20, 90), tag="Follow-up", hidden=True, **T))
    t.append(fn("Follow-up: many draws", "stopping_value", 5000, tag="Follow-up", hidden=True, **T))
    t.append(fn("Follow-up: hidden thresholds", "thresholds", rng.randint(8, 16), tag="Follow-up", hidden=True, **T))
    # last, so that a slow method still gets every other test graded before it runs out of time
    t.append(fn("Best cutoff, 40000 candidates", "best_cutoff", 40000, hidden=True, **T))
    return t
