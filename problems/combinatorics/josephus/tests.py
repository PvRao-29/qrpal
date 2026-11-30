import random
from engine.spec import fn

F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(1505)
    t = [
        fn("Seven people, every third", "survivor", 7, 3, expected=4),
        fn("Forty-one people, every third", "survivor", 41, 3, expected=31),
        fn("Ten people, every second", "survivor", 10, 2, expected=5),
        fn("Every person in turn", "survivor", 5, 1, expected=5),
        fn("Alone", "survivor", 1, 9, expected=1),
        fn("Power of two, every second", "survivor", 64, 2, expected=1),
        fn("One below a power of two", "survivor", 63, 2, expected=63),
        fn("k larger than n", "survivor", 4, 10, expected=4),       # 2, then 3, then 1 leave (by hand),
        fn("Every second, 10^18", "survivor", 10 ** 18, 2),
    ]
    for i in range(3):
        t.append(fn(f"Every second, random huge #{i + 1}", "survivor", rng.randint(10 ** 9, 10 ** 18), 2, hidden=True))
    for i in range(3):
        t.append(fn(f"Random k #{i + 1}", "survivor", rng.randint(1000, 10 ** 5), rng.randint(3, 50), hidden=True))
    t.append(fn("A million people, every 7th", "survivor", 10 ** 6, 7, hidden=True))
    t.append(fn("A million people, k = 999,983", "survivor", 10 ** 6, 999983, hidden=True))
    t.append(fn("k much larger than n", "survivor", 1000, 10 ** 6, hidden=True))
    t += [
        fn("Follow-up: the first to leave", "kth_eliminated", 7, 3, 1, expected=3, **F),
        fn("Follow-up: the fourth to leave", "kth_eliminated", 7, 3, 4, expected=7, **F),
        fn("Follow-up: the last is the survivor", "kth_eliminated", 7, 3, 7, expected=4, **F),
        fn("Follow-up: every second, ninth to leave", "kth_eliminated", 10, 2, 9, expected=9, **F),
        fn("Follow-up: random #1", "kth_eliminated", 5000, 17, 2500, hidden=True, **F),
        fn("Follow-up: random #2", "kth_eliminated", rng.randint(10 ** 4, 10 ** 5), rng.randint(2, 10 ** 6),
           rng.randint(1, 10 ** 4), hidden=True, **F),
        fn("Follow-up: a million people, m = 900,000", "kth_eliminated", 10 ** 6, 12, 900000, hidden=True, **F),
    ]
    return t
