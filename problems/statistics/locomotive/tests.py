import random
from engine.spec import fn

T = {"rtol": 1e-9}


def tests():
    rng = random.Random(202)
    t = [
        fn("One locomotive, number 60", "estimate_n", [60], expected=[60, 119.0], **T),
        fn("Four serials", "estimate_n", [19, 40, 42, 60], expected=[60, 74.0], **T),
        fn("Unsorted input", "estimate_n", [7, 3, 12], expected=[12, 15.0], **T),
        fn("Two serials", "estimate_n", [5, 1], expected=[5, 6.5], **T),
        fn("Every serial up to the max was seen", "estimate_n", [2, 3, 1], expected=[3, 3.0], **T),
    ]
    for i, (big, k) in enumerate(((50, 1), (400, 7), (10000, 30), (90, 12))):
        t.append(fn(f"Random sample #{i + 1}", "estimate_n", rng.sample(range(1, big + 1), k), hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: one draw sits in the middle", "expected_sample_max", 1, 2.0, expected=1.0, **F, **T),
        fn("Follow-up: nine draws from U(0, 10)", "expected_sample_max", 9, 10.0, expected=9.0, **F, **T),
        fn("Follow-up: three draws from U(0, 1)", "expected_sample_max", 3, 1.0, expected=0.75, **F, **T),
        fn("Follow-up: unbiased, single draw", "unbiased_theta", [3.0], expected=6.0, **F, **T),
        fn("Follow-up: unbiased, three draws", "unbiased_theta", [0.2, 0.9, 0.5], expected=1.2, **F, **T),
    ]
    for i in range(2):
        t.append(fn(f"Follow-up: random n and theta #{i + 1}", "expected_sample_max", rng.randint(2, 60),
                    round(rng.uniform(0.5, 50), 3), hidden=True, **F, **T))
    for i, n in enumerate((2, 7, 25)):
        theta = rng.uniform(1, 20)
        xs = [round(rng.uniform(0, theta), 3) for _ in range(n)]
        t.append(fn(f"Follow-up: random draws #{i + 1}", "unbiased_theta", xs, hidden=True, **F, **T))
    return t
