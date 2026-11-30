import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
P2 = {"tag": "Part 2", "rtol": 1e-9, "atol": 1e-12}


def tests():
    rng = random.Random(3615)
    t = [
        fn("One auction", "kyle_one", 4, 9, expected={"lambda": 1 / 3, "beta": 1.5, "posterior_var": 2.0, "profit": 3.0}, **T),
        fn("Equal variances", "kyle_one", 1, 1, expected={"lambda": 0.5, "beta": 1.0, "posterior_var": 0.5, "profit": 0.5}, **T),
        fn("Little noise", "kyle_one", 25, 0.01, expected={"lambda": 25.0, "beta": 0.02, "posterior_var": 12.5, "profit": 0.25}, **T),
        fn("Lots of noise", "kyle_one", 0.5, 800, **T),
        fn("Part 2: one auction again", "kyle_auctions", 4, 9, 1,
           expected={"lambda": [1 / 3], "beta": [1.5], "var": [2.0], "profit": 3.0}, **P2),
        fn("Part 2: two auctions", "kyle_auctions", 4, 9, 2, **P2),
        fn("Part 2: ten auctions", "kyle_auctions", 1, 1, 10, **P2),
        fn("Part 2: fifty auctions", "kyle_auctions", 2.5, 0.3, 50, **P2),
        fn("Part 2: many auctions, extreme variances", "kyle_auctions", 0.001, 1000, 120, **P2),
    ]
    for i in range(3):
        t.append(fn(f"Random one-auction market #{i + 1}", "kyle_one", round(rng.uniform(0.001, 1000), 3),
                    round(rng.uniform(0.001, 1000), 3), hidden=True, **T))
    for i in range(4):
        t.append(fn(f"Part 2: random market #{i + 1}", "kyle_auctions", round(rng.uniform(0.01, 100), 3),
                    round(rng.uniform(0.01, 100), 3), rng.choice([2, 3, 7, 25, 80, 200]), hidden=True, **P2))
    return t
