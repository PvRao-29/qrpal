import random
from engine.spec import fn

F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(112)
    t = [
        fn("One tester, one round", "max_bottles", 1, 1, expected=2),
        fn("Ten testers, one round", "max_bottles", 10, 1, expected=1024),
        fn("Ten testers, two rounds", "max_bottles", 10, 2, expected=59049),
        fn("No testers", "max_bottles", 0, 3, expected=1),
        fn("One tester, five rounds", "max_bottles", 1, 5, expected=6),
        fn("A thousand bottles, one round", "min_testers", 1000, 1, expected=10),
        fn("One bottle needs nobody", "min_testers", 1, 4, expected=0),
        fn("Exactly a power", "min_testers", 9, 2, expected=2),
        fn("One past a power", "min_testers", 10, 2, expected=3),
        fn("Two bottles", "min_testers", 2, 1, expected=1),
        fn("1024 and 1025 bottles differ", "min_testers", 1025, 1, expected=11),
        fn("An exact power of five", "min_testers", 125, 4, expected=3),
    ]
    for i in range(3):
        t.append(fn(f"Random testers and rounds #{i + 1}", "max_bottles", rng.randint(2, 40), rng.randint(1, 12), hidden=True))
    for i in range(3):
        t.append(fn(f"Random bottles and rounds #{i + 1}", "min_testers", rng.randint(50, 10 ** 9), rng.randint(1, 6), hidden=True))
    t.append(fn("A large exact power of three", "min_testers", 3 ** 31, 2, expected=31, hidden=True))
    t.append(fn("One more than a large power of three", "min_testers", 3 ** 31 + 1, 2, expected=32, hidden=True))
    t.append(fn("One more than a large power of two", "min_testers", 2 ** 60 + 1, 1, expected=61, hidden=True))
    t.append(fn("A huge count", "min_testers", 10 ** 30, 9, expected=30, hidden=True))
    t.append(fn("An exact power of six", "min_testers", 6 ** 11, 5, expected=11, hidden=True))

    t += [
        fn("Follow-up: nothing to find", "min_weighings", 1, expected=0, **F),
        fn("Follow-up: two coins", "min_weighings", 2, expected=1, **F),
        fn("Follow-up: three coins", "min_weighings", 3, expected=1, **F),
        fn("Follow-up: nine coins", "min_weighings", 9, expected=2, **F),
        fn("Follow-up: ten coins", "min_weighings", 10, expected=3, **F),
    ]
    for i in range(2):
        t.append(fn(f"Follow-up: random coins #{i + 1}", "min_weighings", rng.randint(30, 10 ** 6), hidden=True, **F))
    t.append(fn("Follow-up: a large exact power", "min_weighings", 3 ** 34, expected=34, hidden=True, **F))
    t.append(fn("Follow-up: one more than a large power", "min_weighings", 3 ** 34 + 1, expected=35, hidden=True, **F))
    return t
