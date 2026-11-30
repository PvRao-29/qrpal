import random
from engine.spec import fn

P, Q = 10 ** 9 + 7, 998244353
F = {"tag": "Follow-up"}
US = [1, 5, 10, 25, 50]


def tests():
    rng = random.Random(1509)
    t = [
        fn("Five from 1, 2, 5", "ways_unordered", 5, [1, 2, 5], P, expected=4),
        fn("A dollar in US coins", "ways_unordered", 100, US, P, expected=292),
        fn("Impossible", "ways_unordered", 3, [2], P, expected=0),
        fn("Pay nothing", "ways_unordered", 0, [3, 7], P, expected=1),
        fn("Coins in any order", "ways_unordered", 10, [5, 2, 3], P, expected=4),     # 5+5, 5+3+2, 3+3+2+2, 2*5
        fn("Ordered: five from 1, 2, 5", "ways_ordered", 5, [1, 2, 5], P, expected=9),
        fn("Ordered: Fibonacci", "ways_ordered", 10, [1, 2], P, expected=89),
        fn("Ordered: pay nothing", "ways_ordered", 0, [4], P, expected=1),
        fn("Ordered: binary", "ways_ordered", 6, [1, 2, 3, 4, 5, 6], P, expected=32),  # compositions of 6
    ]
    t.append(fn("Ten dollars in US coins", "ways_unordered", 1000, US, P, hidden=True))
    t.append(fn("A thousand dollars, euro coins and notes", "ways_unordered", 100000,
                [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000], P, hidden=True))
    t.append(fn("A thousand dollars in small coins", "ways_unordered", 100000, [1, 2, 5, 10, 20, 50], P, hidden=True))
    t.append(fn("Forty random coins, amount 10^5", "ways_unordered", 100000,
                sorted(rng.sample(range(1, 10001), 40)), Q, hidden=True))
    t.append(fn("Random small coins", "ways_unordered", rng.randint(2000, 3000), sorted(rng.sample(range(1, 60), 8)), P,
                hidden=True))
    t.append(fn("Ordered: random", "ways_ordered", rng.randint(500, 2000), sorted(rng.sample(range(1, 40), 6)), P,
                hidden=True))
    t.append(fn("Ordered: amount 10^5, small coins", "ways_ordered", 100000, [3, 7, 11, 13, 29, 31], P, hidden=True))
    t.append(fn("Ordered: fifty coins", "ways_ordered", 100000, sorted(rng.sample(range(1, 10001), 50)), Q, hidden=True))
    t += [
        fn("Follow-up: one way", "ways_limited", 10, [1, 2, 5], [2, 3, 1], P, expected=1, **F),
        fn("Follow-up: limits that do not bind", "ways_limited", 5, [1, 2, 5], [5, 2, 1], P, expected=4, **F),
        fn("Follow-up: a limit of zero", "ways_limited", 4, [1, 2], [0, 5], P, expected=1, **F),
        fn("Follow-up: huge limits", "ways_limited", 100, US, [10 ** 9] * 5, P, expected=292, **F),
        fn("Follow-up: one coin of each", "ways_limited", 10, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], [1] * 10, P,
           expected=10, **F),                                                          # distinct parts of 10
    ]
    cs = sorted(rng.sample(range(1, 200), 12))
    t.append(fn("Follow-up: random limits", "ways_limited", 3000, cs, [rng.randint(0, 30) for _ in cs], P, hidden=True, **F))
    cs = sorted(rng.sample(range(1, 10001), 30))
    t.append(fn("Follow-up: amount 10^5, random limits", "ways_limited", 100000, cs,
                [rng.randint(0, 10 ** 9) if i % 3 else rng.randint(0, 20) for i in range(30)], Q, hidden=True, **F))
    return t
