import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}


def tests():
    rng = random.Random(1523)
    t = [
        fn("Ten into three", "split_max_product", 10, 3, expected=36),
        fn("All ones", "split_max_product", 10, 10, expected=1),
        fn("One part", "split_max_product", 17, 1, expected=17),
        fn("Too many parts", "split_max_product", 3, 5, expected=None),
        fn("Zero parts", "split_max_product", 3, 0, expected=None),
        fn("Neyman, caps not binding", "min_cost_capped", [1, 4, 9], 6, [10, 10, 10], expected=[6.0, [1.0, 2.0, 3.0]], **T),
        fn("Neyman, one cap binding", "min_cost_capped", [1, 4, 9], 6, [10, 10, 2],
           expected=[6.75, [4 / 3, 8 / 3, 2.0]], **T),
        fn("Neyman, infeasible", "min_cost_capped", [1, 4], 10, [3, 3], expected=None, **T),
        fn("Neyman, every cap binding", "min_cost_capped", [2, 3], 5, [2, 3], expected=[2.0, [2.0, 3.0]], **T),
        fn("Neyman, one stratum", "min_cost_capped", [7], 2, [5], expected=[3.5, [2.0]], **T),
        fn("Whole units, one big stratum", "min_cost_integer", [100, 1, 1], 10, expected=14.5, **T),
        fn("Whole units, one stratum", "min_cost_integer", [5], 7, expected=5 / 7, **T),
        fn("Whole units, exactly one each", "min_cost_integer", [3, 4, 5], 3, expected=12.0, **T),
        fn("Whole units, not enough", "min_cost_integer", [3, 4, 5], 2, expected=None, **T),
        fn("Whole units, equal strata", "min_cost_integer", [6, 6, 6], 7, expected=6 / 3 + 6 / 2 + 6 / 2, **T),
    ]
    for i, (tot, k) in enumerate([(95, 7), (120, 13), (7999, 1234), (8000, 2)]):
        t.append(fn(f"Split #{i + 1}", "split_max_product", tot, k, hidden=True))
    for i in range(2):
        n = rng.randint(5, 40)
        costs = [round(rng.uniform(0.01, 100), 4) for _ in range(n)]
        caps = [round(rng.uniform(0.5, 20), 3) for _ in range(n)]
        B = round(sum(caps) * rng.uniform(0.3, 0.95), 3)
        t.append(fn(f"Neyman, random caps #{i + 1}", "min_cost_capped", costs, B, caps, hidden=True, **T))
    n = 3000
    costs = [round(rng.lognormvariate(0, 2), 4) + 0.001 for _ in range(n)]
    caps = [rng.randint(1, 1000) for _ in range(n)]
    t.append(fn("Neyman, 3000 strata", "min_cost_capped", costs, 0.6 * sum(caps), caps, hidden=True, **T))
    t.append(fn("Neyman, huge budget, no binding caps", "min_cost_capped", [1.0, 2.0, 3.0], 10 ** 12, [10 ** 12] * 3,
                hidden=True, **T))
    for i in range(2):
        n = rng.randint(3, 8)
        costs = [rng.randint(1, 50) for _ in range(n)]
        t.append(fn(f"Whole units, small random #{i + 1}", "min_cost_integer", costs, n + rng.randint(0, 12), hidden=True, **T))
    costs = [rng.randint(1, 10 ** 6) for _ in range(200)]
    t.append(fn("Whole units, 200 strata, 10^5 units", "min_cost_integer", costs, 10 ** 5, hidden=True, **T))
    costs = [rng.randint(1, 10 ** 6) for _ in range(10 ** 4)]
    t.append(fn("Whole units, 10^4 strata, 10^12 units", "min_cost_integer", costs, 10 ** 12, hidden=True, **T))
    t.append(fn("Whole units, tied strata", "min_cost_integer", [12] * 6 + [3] * 4, 37, hidden=True, **T))
    return t
