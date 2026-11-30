import math
import random
from engine.spec import fn

F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(1502)
    t = [
        fn("Size 3", "mountains", 3, expected=5),
        fn("Size 10", "mountains", 10, expected=16796),
        fn("The empty range", "mountains", 0, expected=1),
        fn("Size 1", "mountains", 1, expected=1),
        fn("Size 3, one return", "mountains_with_returns", 3, 1, expected=2),
        fn("Size 3, two returns", "mountains_with_returns", 3, 2, expected=2),
        fn("Size 3, three returns", "mountains_with_returns", 3, 3, expected=1),
        fn("Size 4, two returns", "mountains_with_returns", 4, 2, expected=5),
        fn("Too many returns", "mountains_with_returns", 4, 5, expected=0),
        fn("Empty range, zero returns", "mountains_with_returns", 0, 0, expected=1),
        fn("Size 6, one return", "mountains_with_returns", 6, 1, expected=42),     # U (any size-5 range) D
    ]
    t.append(fn("Size 2000", "mountains", 2000, hidden=True))
    t.append(fn("Size 3000", "mountains", 3000, hidden=True))
    for i in range(3):
        n = rng.randint(20, 120)
        t.append(fn(f"Random returns #{i + 1}", "mountains_with_returns", n, rng.randint(1, n), hidden=True))
    t.append(fn("Size 3000, 40 returns", "mountains_with_returns", 3000, 40, hidden=True))
    t.append(fn("Size 2500, every step a return", "mountains_with_returns", 2500, 2500, expected=1, hidden=True))
    t += [
        fn("Follow-up: size 3, two peaks", "mountains_with_peaks", 3, 2, expected=3, **F),
        fn("Follow-up: size 4, two peaks", "mountains_with_peaks", 4, 2, expected=6, **F),
        fn("Follow-up: one peak", "mountains_with_peaks", 7, 1, expected=1, **F),
        fn("Follow-up: zero peaks", "mountains_with_peaks", 5, 0, expected=0, **F),
        fn("Follow-up: size 5, three peaks", "mountains_with_peaks", 5, 3, **F),
    ]
    for i in range(2):
        n = rng.randint(15, 60)
        t.append(fn(f"Follow-up: random #{i + 1}", "mountains_with_peaks", n, rng.randint(1, n), hidden=True, **F))
    t.append(fn("Follow-up: size 3000, 1000 peaks", "mountains_with_peaks", 3000, 1000, hidden=True, **F))
    return t
