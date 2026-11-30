import random
from engine.spec import fn

F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(303)
    t = [
        fn("Statement example", "count_pairs", [3, -3, 5, -5, 3], 0, expected=3),
        fn("Four equal values: every pair of them counts", "count_pairs", [4, 4, 4, 4], 8, expected=6),
        fn("An order cannot pair with itself", "count_pairs", [5, 1, 9], 10, expected=1),
        fn("Duplicates on both sides", "count_pairs", [1, 1, 2, 2, 3, 3], 4, expected=5),
        fn("Zeros netting to zero", "count_pairs", [0, 0, 0], 0, expected=3),
        fn("No pair", "count_pairs", [1, 2, 3], 100, expected=0),
        fn("Empty", "count_pairs", [], 0, expected=0),
    ]
    for i, (n, span, target) in enumerate([(40, 5, 3), (400, 20, -6), (3000, 300, 0)]):
        nums = [rng.randint(-span, span) for _ in range(n)]
        t.append(fn(f"Random book #{i + 1}", "count_pairs", nums, target, hidden=True))
    big = [rng.randint(-5000, 5000) for _ in range(200000)]
    t.append(fn("Large book, odd target (needs a hash map)", "count_pairs", big, 37, hidden=True))
    t.append(fn("Large book, target zero (needs a hash map)", "count_pairs", big, 0, hidden=True))

    t += [
        fn("Follow-up: statement example, sorted", "count_pairs_sorted", [-5, -3, 3, 3, 5], 0, expected=3, **F),
        fn("Follow-up: one long run", "count_pairs_sorted", [4, 4, 4, 4], 8, expected=6, **F),
        fn("Follow-up: runs on both sides", "count_pairs_sorted", [1, 1, 2, 2, 3, 3], 4, expected=5, **F),
        fn("Follow-up: no pair", "count_pairs_sorted", [1, 2, 4, 7], 100, expected=0, **F),
    ]
    for i, (n, span, target) in enumerate([(50, 4, 2), (500, 25, -1), (4000, 60, 10)]):
        nums = sorted(rng.randint(-span, span) for _ in range(n))
        t.append(fn(f"Follow-up: random sorted book #{i + 1}", "count_pairs_sorted", nums, target, hidden=True, **F))
    t.append(fn("Follow-up: large sorted book", "count_pairs_sorted", sorted(big), 0, hidden=True, **F))
    return t


def scale(n):
    rng = random.Random(n)
    return fn(f"n={n}", "count_pairs", [rng.randint(-n, n) for _ in range(n)], 0)


SCALE = {"sizes": [1000, 2000, 4000, 8000, 16000, 32000, 64000], "label": "n = len(nums)", "per_op": False}
