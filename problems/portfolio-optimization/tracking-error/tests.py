import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
S3 = [[0.04, 0.018, 0.0], [0.018, 0.0225, 0.0], [0.0, 0.0, 0.01]]
MU3 = [0.08, 0.06, 0.03]


def _cov(rng, n):
    vol = [rng.uniform(0.1, 0.4) for _ in range(n)]
    load = [rng.uniform(0.2, 1.0) for _ in range(n)]
    c = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            rho = 1.0 if i == j else 0.85 * load[i] * load[j]
            c[i][j] = c[j][i] = round(vol[i] * vol[j] * rho, 6)
    return c


def _w(rng, n):
    w = [rng.uniform(0, 1) for _ in range(n)]
    return [round(v / sum(w), 5) for v in w]


def tests():
    rng = random.Random(9704)
    C20 = _cov(rng, 20)
    w20, b20 = _w(rng, 20), _w(rng, 20)
    mu20 = [round(rng.uniform(0.02, 0.12), 4) for _ in range(20)]
    t = [
        fn("Tracking error: worked example", "tracking_error", [0.5, 0.3, 0.2], [0.4, 0.4, 0.2], S3,
           expected=math.sqrt(0.000265), **T),
        fn("Information ratio: worked example", "information_ratio", [0.5, 0.3, 0.2], [0.4, 0.4, 0.2], MU3, S3,
           expected=0.002 / math.sqrt(0.000265), **T),
        fn("Holding the benchmark: no tracking error", "tracking_error", [0.4, 0.4, 0.2], [0.4, 0.4, 0.2], S3, expected=0.0, **T),
        fn("Holding the benchmark: no information ratio", "information_ratio", [0.4, 0.4, 0.2], [0.4, 0.4, 0.2], MU3, S3,
           expected=None),
        # identical assets 0 and 1: swapping between them is invisible to the risk model
        fn("Swapping between identical assets", "information_ratio", [0.6, 0.2, 0.2], [0.4, 0.4, 0.2], [0.05, 0.07, 0.03],
           [[0.04, 0.04, 0.0], [0.04, 0.04, 0.0], [0.0, 0.0, 0.01]], expected=None),
        fn("Cash against a fully invested benchmark", "tracking_error", [0.45, 0.45, 0.0], [0.5, 0.3, 0.2], S3, **T),
        fn("Negative information ratio", "information_ratio", [0.3, 0.5, 0.2], [0.4, 0.4, 0.2], MU3, S3, **T),
    ]
    t += [
        fn("Twenty assets", "tracking_error", w20, b20, C20, hidden=True, **T),
        fn("Twenty assets: information ratio", "information_ratio", w20, b20, mu20, C20, hidden=True, **T),
        fn("One asset, overweight", "information_ratio", [1.2], [1.0], [0.06], [[0.04]], hidden=True, expected=0.3, **T),
    ]
    F = {"tag": "Follow-up"}
    C6 = _cov(rng, 6)
    t += [
        fn("Follow-up: best bet, two uncorrelated assets", "best_active", [0.08, 0.10], [[0.04, 0], [0, 0.09]], 0.05,
           expected=[-0.05 / math.sqrt(0.13), 0.05 / math.sqrt(0.13)], **F, **T),
        fn("Follow-up: best bet, three assets", "best_active", MU3, S3, 0.04, **F, **T),
        fn("Follow-up: constant expected returns", "best_active", [0.05, 0.05, 0.05], S3, 0.04, expected=None, **F),
        fn("Follow-up: not positive definite", "best_active", [0.05, 0.07], [[0.04, 0.04], [0.04, 0.04]], 0.02, expected=None, **F),
        fn("Follow-up: best bet, six assets", "best_active", [round(rng.uniform(0.02, 0.12), 4) for _ in range(6)], C6, 0.03,
           hidden=True, **F, **T),
        fn("Follow-up: best bet, nearly constant means", "best_active", [round(0.06 + rng.uniform(-1, 1) * 1e-6, 10) for _ in range(6)],
           C6, 0.03, hidden=True, **F, **T),
        # d = [0.002, 0.002, 0.005, -0.002]: mean 0.00175, sample variance 2.475e-5 / 3
        fn("Follow-up: realised, four periods", "realised_tracking", [0.012, -0.004, 0.02, 0.007], [0.01, -0.006, 0.015, 0.009], 252,
           expected=[math.sqrt(8.25e-6 * 252), 0.00175 / math.sqrt(8.25e-6) * math.sqrt(252)], **F, **T),
        fn("Follow-up: realised, one period", "realised_tracking", [0.01], [0.0], 252, expected=None, **F),
        fn("Follow-up: realised, constant active return", "realised_tracking", [0.375, 0.125, -0.25], [0.25, 0.0, -0.375], 12,
           expected=None, **F),
        fn("Follow-up: realised, empty", "realised_tracking", [], [], 252, expected=None, **F),
    ]
    bench = [round(rng.gauss(0.0004, 0.01), 6) for _ in range(2000)]
    port = [round(b + rng.gauss(0.0001, 0.002), 6) for b in bench]
    t += [
        fn("Follow-up: realised, 2000 days", "realised_tracking", port, bench, 252, hidden=True, **F, **T),
        fn("Follow-up: realised, 60 months near a level of 1", "realised_tracking",
           [round(1 + rng.gauss(0, 1e-4), 8) for _ in range(60)], [1.0] * 60, 12, hidden=True, **F, **T),
    ]
    return t
