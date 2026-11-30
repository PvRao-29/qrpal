import random
from engine.spec import fn

F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(1508)
    t = [
        fn("Four beads, two colours", "necklaces", 4, 2, expected=6),
        fn("Six beads, two colours", "necklaces", 6, 2, expected=14),
        fn("Three beads, three colours", "necklaces", 3, 3, expected=11),
        fn("One bead", "necklaces", 1, 5, expected=5),
        fn("One colour", "necklaces", 9, 1, expected=1),
        fn("Prime length", "necklaces", 7, 2, expected=20),      # (2^7 - 2)/7 + 2
        fn("Bracelets: four beads, two colours", "bracelets", 4, 2, expected=6),
        fn("Bracelets: six beads, two colours", "bracelets", 6, 2, expected=13),
        fn("Bracelets: three beads, three colours", "bracelets", 3, 3, expected=10),
        fn("Bracelets: two beads", "bracelets", 2, 3, expected=6),
        fn("Bracelets: ten beads, three colours", "bracelets", 10, 3),
    ]
    for i in range(3):
        n = rng.randint(20, 400)
        t.append(fn(f"Random necklace #{i + 1}", "necklaces", n, rng.randint(2, 50), hidden=True))
    t.append(fn("Highly composite length", "necklaces", 720, 7, hidden=True))
    t.append(fn("Long necklace, many colours", "necklaces", 2000, 100, hidden=True))
    for i in range(2):
        n = rng.randint(20, 400)
        t.append(fn(f"Random bracelet #{i + 1}", "bracelets", n, rng.randint(2, 50), hidden=True))
    t.append(fn("Odd bracelet", "bracelets", 1999, 3, hidden=True))
    t.append(fn("Even bracelet, many colours", "bracelets", 1260, 1000, hidden=True))
    t += [
        fn("Follow-up: two and two", "necklaces_with_counts", [2, 2], expected=2, **F),
        fn("Follow-up: three and three", "necklaces_with_counts", [3, 3], expected=4, **F),
        fn("Follow-up: one odd bead", "necklaces_with_counts", [1, 5], expected=1, **F),
        fn("Follow-up: unused colour", "necklaces_with_counts", [0, 4, 0], expected=1, **F),
        fn("Follow-up: three colours", "necklaces_with_counts", [2, 2, 2], **F),
        fn("Follow-up: all different", "necklaces_with_counts", [1, 1, 1, 1, 1], expected=24, **F),
    ]
    for i in range(2):
        cs = [rng.randint(0, 12) for _ in range(rng.randint(2, 5))]
        cs[0] += 1
        t.append(fn(f"Follow-up: random counts #{i + 1}", "necklaces_with_counts", cs, hidden=True, **F))
    t.append(fn("Follow-up: 1,200 beads with a common factor", "necklaces_with_counts", [600, 360, 240],
                hidden=True, **F))
    t.append(fn("Follow-up: 2,000 beads, ten colours", "necklaces_with_counts", [200] * 10, hidden=True, **F))
    return t
