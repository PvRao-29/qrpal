import itertools
import random
from engine.spec import fn

PATS = [list(p) for p in itertools.permutations([1, 2, 3])]


def tests():
    rng = random.Random(1524)
    t = [
        fn("132, n = 4", "avoiders3", 4, [1, 3, 2], expected=14),
        fn("123, n = 4", "avoiders3", 4, [1, 2, 3], expected=14),
        fn("321, n = 6", "avoiders3", 6, [3, 2, 1], expected=132),
        fn("Empty permutation", "avoiders3", 0, [2, 3, 1], expected=1),
        fn("Erdos-Szekeres", "avoid_two3", 5, [1, 2, 3], [3, 2, 1], expected=0),
        fn("123 and 321, n = 4", "avoid_two3", 4, [1, 2, 3], [3, 2, 1], expected=4),
        fn("132 and 213, n = 5", "avoid_two3", 5, [1, 3, 2], [2, 1, 3], expected=16),
        fn("123 and 231, n = 5", "avoid_two3", 5, [1, 2, 3], [2, 3, 1], expected=11),
        fn("1234, n = 5", "avoiders_1234", 5, expected=103),
        fn("1234, n = 9", "avoiders_1234", 9, expected=94359),
        fn("1234, n = 3", "avoiders_1234", 3, expected=6),
        fn("1234, n = 0", "avoiders_1234", 0, expected=1),
    ]
    for i in range(3):
        t.append(fn(f"Random pattern, random n #{i + 1}", "avoiders3", rng.randint(10, 400), rng.choice(PATS), hidden=True))
    t.append(fn("Pattern 312, n = 2000", "avoiders3", 2000, [3, 1, 2], hidden=True))
    pairs = list(itertools.combinations(PATS, 2))
    for i, (p, q) in enumerate(pairs):
        n = 8 if i % 3 == 0 else rng.randint(9, 12)
        t.append(fn(f"Pair {''.join(map(str, p))}, {''.join(map(str, q))}", "avoid_two3", n, p, q, hidden=True))
    t.append(fn("Pair 231, 321 at n = 2000", "avoid_two3", 2000, [3, 2, 1], [2, 3, 1], hidden=True))
    t.append(fn("Pair 321, 132 at n = 2000", "avoid_two3", 2000, [3, 2, 1], [1, 3, 2], hidden=True))
    t.append(fn("1234, n = 20", "avoiders_1234", 20, hidden=True))
    t.append(fn("1234, random n", "avoiders_1234", rng.randint(30, 120), hidden=True))
    t.append(fn("1234, n = 300", "avoiders_1234", 300, hidden=True))
    return t
