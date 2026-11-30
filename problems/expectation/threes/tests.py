import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up"}
S = {"tag": "Stretch", "rtol": 1e-9}
LOW_HEAVY = [1, 1, 2, 2, 3, 3, 3, 4, 5, 6]        # random rolls lean towards low faces, where the decisions are


def tests():
    rng = random.Random(670)
    t = [
        fn("One die", "threes_value", 1, expected=3.0, **T),
        fn("Two dice", "threes_value", 2, expected=79 / 18, **T),
        fn("Three dice", "threes_value", 3, expected=2261 / 432, **T),
        fn("Five dice: the usual game", "threes_value", 5, expected=13613549985 / 6 ** 12, **T),
        fn("Follow-up: one must be kept", "best_keep", [6, 5], expected=[5], **F),
        fn("Follow-up: a single die", "best_keep", [4], expected=[4], **F),
        fn("Follow-up: keep the threes", "best_keep", [4, 3, 6, 3, 5], expected=[3, 3], **F),
        fn("Follow-up: 3-3-2-2, keep everything", "best_keep", [3, 3, 2, 2], expected=[2, 2, 3, 3], **F),
        fn("Follow-up: 3-2-2-2, re-roll every 2", "best_keep", [3, 2, 2, 2], expected=[3], **F),
        fn("Follow-up: 1-2-2", "best_keep", [1, 2, 2], expected=[1, 2, 2], **F),
        fn("Follow-up: 1-2-4", "best_keep", [1, 2, 4], expected=[1], **F),
        fn("Four dice", "threes_value", 4, expected=544369 / 93312, hidden=True, **T),
        fn("Six dice", "threes_value", 6, expected=2051352982103 / 313456656384, hidden=True, **T),
        fn("Seven dice", "threes_value", 7, expected=148004559123146699 / 21936950640377856, hidden=True, **T),
        fn("Roll 3-3-3-2-2", "best_keep", [3, 3, 3, 2, 2], expected=[2, 2, 3, 3, 3], hidden=True, **F),
        fn("Roll 3-3-2-2-2", "best_keep", [3, 3, 2, 2, 2], expected=[3, 3], hidden=True, **F),
        fn("Roll 3-1-2-4", "best_keep", [3, 1, 2, 4], expected=[3], hidden=True, **F),
    ]
    for i, size in enumerate((3, 5, 6, 7, 7)):
        t.append(fn(f"Random roll #{i + 1}", "best_keep", [rng.choice(LOW_HEAVY) for _ in range(size)], hidden=True, **F))
    t.append(fn("Stretch: ten dice", "threes_value", 10, **S))
    t.append(fn("Stretch: twelve dice", "threes_value", 12, hidden=True, **S))
    t.append(fn("Stretch: fifteen dice", "threes_value", 15, hidden=True, **S))
    return t
