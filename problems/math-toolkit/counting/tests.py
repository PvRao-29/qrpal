import random
from engine.spec import fn

F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(101)
    t = [
        fn("Pairs from five", "choose", 5, 2, expected=10),
        fn("Five-card hands", "choose", 52, 5, expected=2598960),
        fn("Choose nothing", "choose", 10, 0, expected=1),
        fn("Empty from empty", "choose", 0, 0, expected=1),
        fn("More than there are", "choose", 4, 7, expected=0),
        fn("Negative k", "choose", 6, -1, expected=0),
        fn("Too big for a float", "choose", 100, 50, expected=100891344545564193334812497256),
        fn("Huge n, tiny k", "choose", 10 ** 18, 2, expected=499999999999999999500000000000000000),
        fn("Two letters", "arrangements", [2, 1], expected=3),
        fn("MISSISSIPPI", "arrangements", [1, 4, 4, 2], expected=34650),
        fn("All letters different", "arrangements", [1, 1, 1, 1], expected=24),
        fn("One repeated letter", "arrangements", [5], expected=1),
        fn("Empty word", "arrangements", [], expected=1),
        fn("Zero counts are ignored", "arrangements", [0, 3, 0, 2], expected=10),
    ]
    for i in range(3):
        n = rng.randint(30, 400)
        t.append(fn(f"Random n and k #{i + 1}", "choose", n, rng.randint(0, n), hidden=True))
    t.append(fn("k close to n (use the symmetry)", "choose", 10 ** 12, 10 ** 12 - 3, hidden=True))
    t.append(fn("Large n, k = 40", "choose", 10 ** 15 + 7, 40, hidden=True))
    t.append(fn("Bridge deals", "arrangements", [13, 13, 13, 13],
                expected=53644737765488792839237440000, hidden=True))
    for i in range(2):
        counts = [rng.randint(0, 9) for _ in range(rng.randint(3, 8))]
        t.append(fn(f"Random word #{i + 1}", "arrangements", counts, hidden=True))

    t += [
        fn("Follow-up: two parts", "count_sums", 2, 2, False, expected=3, **F),
        fn("Follow-up: ten as three non-negative parts", "count_sums", 10, 3, False, expected=66, **F),
        fn("Follow-up: ten as three positive parts", "count_sums", 10, 3, True, expected=36, **F),
        fn("Follow-up: one part", "count_sums", 5, 1, False, expected=1, **F),
        fn("Follow-up: zero as four parts", "count_sums", 0, 4, False, expected=1, **F),
        fn("Follow-up: not enough to go round", "count_sums", 3, 5, True, expected=0, **F),
        fn("Follow-up: exactly one each", "count_sums", 5, 5, True, expected=1, **F),
    ]
    for i in range(3):
        t.append(fn(f"Follow-up: random sums #{i + 1}", "count_sums", rng.randint(5, 200), rng.randint(2, 12),
                    bool(i % 2), hidden=True, **F))
    t.append(fn("Follow-up: a large total", "count_sums", 10 ** 12, 4, True, hidden=True, **F))
    return t
