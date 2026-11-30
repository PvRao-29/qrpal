import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}


def tests():
    rng = random.Random(41)
    F = {"tag": "Follow-up"}
    t = [
        fn("2x2: singular", "eigs_2x2", 1, 2, 4, expected=[5.0, 0.0], **T),
        fn("2x2: already diagonal, still sorted", "eigs_2x2", 1, 0, 3, expected=[3.0, 1.0], **T),
        fn("2x2: zero trace", "eigs_2x2", 0, 1, 0, expected=[1.0, -1.0], **T),
        fn("2x2: two assets with correlation 0.5", "eigs_2x2", 1, 0.5, 1, expected=[1.5, 0.5], **T),
        fn("Rank one: v = (3, 4)", "eigs_rank_one", [3, 4], expected=[25.0, 0.0], **T),
        fn("Rank one: the zero vector", "eigs_rank_one", [0, 0, 0], expected=[0.0, 0.0, 0.0], **T),
        fn("Equicorrelation: n = 3, rho = 0.5", "eigs_equicorrelation", 3, 0.5, expected=[2.0, 0.5, 0.5], **T),
        fn("Equicorrelation: negative rho reorders", "eigs_equicorrelation", 4, -0.2, expected=[1.2, 1.2, 1.2, 0.4], **T),
        fn("Equicorrelation: perfectly correlated", "eigs_equicorrelation", 4, 1, expected=[4.0, 0.0, 0.0, 0.0], **T),
        fn("Equicorrelation: one variable", "eigs_equicorrelation", 1, 0.7, expected=[1.0], **T),
        fn("Follow-up: two variables", "min_equicorrelation", 2, expected=-1.0, **F, **T),
        fn("Follow-up: three variables", "min_equicorrelation", 3, expected=-0.5, **F, **T),
        fn("Follow-up: plain inverse", "eigs_inverse_and_shift", [4, 2, 1], 0, expected=[1.0, 0.5, 0.25], **F, **T),
        fn("Follow-up: mixed signs do not simply reverse", "eigs_inverse_and_shift", [2, -1], 1, expected=[1.5, 0.0], **F, **T),
        fn("Follow-up: inverse then shift down", "eigs_inverse_and_shift", [0.5, 0.25], -3, expected=[1.0, -1.0], **F, **T),
    ]
    t.append(fn("2x2: random #1", "eigs_2x2", round(rng.uniform(-5, 5), 2), round(rng.uniform(-5, 5), 2), round(rng.uniform(-5, 5), 2), hidden=True, **T))
    t.append(fn("2x2: random diagonal, larger entry second", "eigs_2x2", -1.25, 0, 2.75, hidden=True, **T))
    t.append(fn("Rank one: random v", "eigs_rank_one", [round(rng.uniform(-3, 3), 2) for _ in range(6)], hidden=True, **T))
    t.append(fn("Equicorrelation: random positive rho", "eigs_equicorrelation", rng.randint(5, 12), round(rng.uniform(0.05, 0.95), 3), hidden=True, **T))
    t.append(fn("Equicorrelation: random negative rho", "eigs_equicorrelation", rng.randint(3, 8), round(rng.uniform(-0.12, -0.02), 3), hidden=True, **T))
    t.append(fn("Follow-up: random n", "min_equicorrelation", rng.randint(6, 400), hidden=True, **F, **T))
    eigs = sorted((round(rng.choice([-1, 1]) * rng.uniform(0.2, 5), 2) for _ in range(6)), reverse=True)
    t.append(fn("Follow-up: random spectrum with both signs", "eigs_inverse_and_shift", eigs, round(rng.uniform(-2, 2), 2), hidden=True, **F, **T))
    eigs = sorted((round(rng.uniform(0.2, 5), 2) for _ in range(5)), reverse=True)
    t.append(fn("Follow-up: random positive spectrum", "eigs_inverse_and_shift", eigs, round(rng.uniform(-2, 2), 2), hidden=True, **F, **T))
    return t
