import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}


def tests():
    rng = random.Random(4502)
    t = [
        fn("Three points, unit prior", "map_normal", [1, 2, 3], 1, 0, 1, expected=1.5, **T),    # (3*2) / (3 + 1)
        fn("One point, equal precisions", "map_normal", [4], 4, 0, 4, expected=2.0, **T),
        fn("No data: the prior mean", "map_normal", [], 2.0, 0.7, 1.0, expected=0.7, **T),
        fn("A flat prior is the MLE", "map_normal", [0.3, -1.2, 2.5, 0.9], 1.0, 50.0, 1e100, expected=0.625, **T),
        fn("A sharp prior is the prior mean", "map_normal", [10, 11, 12], 1.0, -5.0, 1e-100, expected=-5.0, **T),
        fn("A typical case", "map_normal", [0.012, -0.004, 0.021, 0.008, 0.015], 0.0004, 0.0, 0.0001, **T),
    ]
    for i in range(4):
        n = rng.choice([1, 5, 40, 500])
        mu = rng.uniform(-3, 3)
        s2 = 10 ** rng.uniform(-2, 1)
        xs = [round(rng.gauss(mu, s2 ** 0.5), 5) for _ in range(n)]
        t.append(fn(f"Random sample, hidden #{i + 1}", "map_normal", xs, s2, round(rng.uniform(-2, 2), 3),
                    10 ** rng.uniform(-3, 2), hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        # w = 1/2: bias = (0 - 1)/2, variance = sigma2 / (4 n) = 1/4
        fn("Follow-up: risk, equal precisions", "map_risk", 1.0, 1, 1.0, 0.0, 1.0, expected=[-0.5, 0.25, 0.5], **F, **T),
        fn("Follow-up: risk when the prior is right", "map_risk", 0.0, 4, 1.0, 0.0, 0.25, expected=[0.0, 0.0625, 0.0625], **F, **T),
        fn("Follow-up: risk when the prior is far off", "map_risk", 3.0, 10, 2.0, 0.0, 0.1, **F, **T),
        fn("Follow-up: risk, hidden", "map_risk", -0.4, 25, 0.8, 0.5, 0.05, hidden=True, **F, **T),
        # Laplace prior: threshold sigma2 / (n b)
        fn("Follow-up: Laplace prior shrinks by a constant", "map_laplace", [1, 2, 3], 1, 0, 1, expected=5 / 3, **F, **T),
        fn("Follow-up: Laplace prior sets a small mean to m0", "map_laplace", [0.1], 1.0, 0.0, 1.0, expected=0.0, **F, **T),
        fn("Follow-up: Laplace prior below m0", "map_laplace", [-4, -2], 2.0, 1.0, 0.5, expected=-1.0, **F, **T),
        fn("Follow-up: Laplace, no data", "map_laplace", [], 1.0, 0.25, 1.0, expected=0.25, **F, **T),
    ]
    for i in range(3):
        n = rng.choice([3, 20, 300])
        xs = [round(rng.gauss(0.2, 1.0), 5) for _ in range(n)]
        t.append(fn(f"Follow-up: Laplace, hidden #{i + 1}", "map_laplace", xs, 1.0, 0.0, 10 ** rng.uniform(-2, 0),
                    hidden=True, **F, **T))
    return t
