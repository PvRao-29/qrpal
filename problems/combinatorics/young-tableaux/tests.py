import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 0}
F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(1521)
    t = [
        fn("Shape 2, 1", "tableaux", [2, 1], expected=2),
        fn("Shape 3, 3 (Catalan)", "tableaux", [3, 3], expected=5),
        fn("Staircase 4, 3, 2, 1", "tableaux", [4, 3, 2, 1], expected=768),
        fn("One row", "tableaux", [7], expected=1),
        fn("One column", "tableaux", [1, 1, 1, 1], expected=1),
        fn("Empty shape", "tableaux", [], expected=1),
        fn("Trailing zeros", "tableaux", [2, 2, 0], expected=2),
        fn("Not a shape", "tableaux", [1, 2], expected=0),
        fn("Two candidates", "prob_ordered_count", [2, 1], expected=2 / 3, **T),
        fn("Three candidates", "prob_ordered_count", [2, 1, 1], expected=0.25, **T),
        fn("Out of order", "prob_ordered_count", [1, 2], expected=0.0, **T),
        fn("Two candidates, tie", "prob_ordered_count", [5, 5], expected=1 / 6, **T),        # (a-b+1)/(a+1)
        fn("Unopposed", "prob_ordered_count", [4], expected=1.0, **T),
        fn("Three equal candidates", "prob_ordered_count", [3, 3, 3], **T),
    ]
    for i in range(2):
        rows = sorted([rng.randint(1, 12) for _ in range(rng.randint(2, 5))], reverse=True)
        t.append(fn(f"Random shape #{i + 1}", "tableaux", rows, hidden=True))
    t.append(fn("Two long rows", "tableaux", [1000, 990], hidden=True))
    t.append(fn("Big staircase", "tableaux", list(range(40, 0, -1)), hidden=True))
    t.append(fn("Three rows of 600", "tableaux", [700, 650, 600], hidden=True))
    t.append(fn("Random election", "prob_ordered_count", sorted([rng.randint(5, 40) for _ in range(4)], reverse=True),
                hidden=True, **T))
    t.append(fn("A close three-way race", "prob_ordered_count", [700, 690, 600], hidden=True, **T))
    t.append(fn("Ten candidates", "prob_ordered_count", [30, 25, 25, 20, 18, 12, 10, 6, 3, 1], hidden=True, **T))
    t += [
        fn("Follow-up: three cells", "total_tableaux", 3, expected=4, **F),
        fn("Follow-up: six cells", "total_tableaux", 6, expected=76, **F),
        fn("Follow-up: no cells", "total_tableaux", 0, expected=1, **F),
        fn("Follow-up: twelve cells", "total_tableaux", 12, **F),
        fn("Follow-up: random", "total_tableaux", rng.randint(20, 40), hidden=True, **F),
        fn("Follow-up: 2000 cells", "total_tableaux", 2000, hidden=True, **F),
    ]
    return t
