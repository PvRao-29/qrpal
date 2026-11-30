import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}


def _r(rng, lo, hi):
    return round(rng.uniform(lo, hi), 2)


def tests():
    rng = random.Random(3609)
    t = [
        fn("Cournot: three firms", "cournot", 100, 1, [10, 20, 30],
           expected={"quantities": [30, 20, 10], "price": 40, "profits": [900, 400, 100]}, **T),
        fn("Cournot: a firm drops out", "cournot", 100, 1, [10, 10, 80],
           expected={"quantities": [30, 30, 0], "price": 40, "profits": [900, 900, 0]}, **T),
        fn("Cournot: monopoly", "cournot", 50, 2, [10], expected={"quantities": [10], "price": 30, "profits": [200]}, **T),
        fn("Cournot: costs above the choke price", "cournot", 20, 1, [25, 30],
           expected={"quantities": [0, 0], "price": 20, "profits": [0, 0]}, **T),
        fn("Cournot: zero costs, many firms", "cournot", 90, 0.5, [0] * 8,
           expected={"quantities": [20] * 8, "price": 10, "profits": [200] * 8}, **T),
        fn("Cournot: a firm exactly at the margin", "cournot", 100, 1, [10, 55],
           expected={"quantities": [45, 0], "price": 55, "profits": [2025, 0]}, **T),
        fn("Cournot: an expensive rival survives", "cournot", 100, 1, [10, 40], **T),
        fn("Bertrand: different costs", "bertrand", 100, 1, [10, 20],
           expected={"quantities": [80, 0], "price": 20, "profits": [800, 0]}, **T),
        fn("Bertrand: the paradox", "bertrand", 100, 1, [10, 10],
           expected={"quantities": [45, 45], "price": 10, "profits": [0, 0]}, **T),
        fn("Bertrand: rival too costly to matter", "bertrand", 100, 1, [10, 90],
           expected={"quantities": [45, 0], "price": 55, "profits": [2025, 0]}, **T),
        fn("Bertrand: three firms, cheapest is last", "bertrand", 60, 2, [30, 25, 12], **T),
        fn("Stackelberg: equal costs", "stackelberg", 100, 1, 10, 10,
           expected={"quantities": [45, 22.5], "price": 32.5, "profits": [1012.5, 506.25]}, **T),
        fn("Stackelberg: the follower stays out anyway", "stackelberg", 100, 1, 0, 60,
           expected={"quantities": [50, 0], "price": 50, "profits": [2500, 0]}, **T),
        # accommodating would mean 62.5 units, past the 55 that keeps the follower out: produce exactly 55
        fn("Stackelberg: limit quantity", "stackelberg", 100, 1, 10, 45,
           expected={"quantities": [55, 0], "price": 45, "profits": [1925, 0]}, **T),
        fn("Stackelberg: a costly leader stays out", "stackelberg", 100, 1, 70, 10,
           expected={"quantities": [0, 45], "price": 55, "profits": [0, 2025]}, **T),
    ]
    for i in range(5):
        n = rng.randint(2, 8)
        t.append(fn(f"Cournot: random market #{i + 1}", "cournot", _r(rng, 50, 200), _r(rng, 0.2, 3),
                    [_r(rng, 0, 120) for _ in range(n)], hidden=True, **T))
    for i in range(3):
        n = rng.randint(1, 5)
        t.append(fn(f"Bertrand: random market #{i + 1}", "bertrand", _r(rng, 50, 200), _r(rng, 0.2, 3),
                    [_r(rng, 0, 120) for _ in range(n)], hidden=True, **T))
    for i in range(5):
        t.append(fn(f"Stackelberg: random market #{i + 1}", "stackelberg", _r(rng, 50, 200), _r(rng, 0.2, 3),
                    _r(rng, 0, 60), _r(rng, 0, 90), hidden=True, **T))
    return t
