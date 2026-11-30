import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-11}


def _cov(rng, n, lo=-0.4, hi=0.9):
    vol = [rng.uniform(0.1, 0.4) for _ in range(n)]
    A = [[rng.uniform(lo, hi) for _ in range(2)] for _ in range(n)]
    spec = [rng.uniform(0.3, 0.7) for _ in range(n)]
    c = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            if i == j:
                rho = 1.0
            else:
                num = sum(A[i][k] * A[j][k] for k in range(2))
                rho = num / ((sum(x * x for x in A[i]) + spec[i] ** 2) * (sum(x * x for x in A[j]) + spec[j] ** 2)) ** 0.5
            c[i][j] = c[j][i] = round(vol[i] * vol[j] * rho, 6)
    return c


def tests():
    rng = random.Random(9706)
    C5 = [[0.04, 0.012, 0.0, 0.006, 0.01], [0.012, 0.09, 0.018, 0.0, 0.02], [0.0, 0.018, 0.0225, -0.004, 0.0],
          [0.006, 0.0, -0.004, 0.0625, 0.015], [0.01, 0.02, 0.0, 0.015, 0.16]]
    MU5 = [0.05, 0.07, 0.04, 0.09, 0.03]
    t = [
        # interior: w = w_gmv + S^-1 (mu - m0 1) / g = (9/13, 4/13) + (-1/26, 1/26)
        fn("Two assets, nothing binds", "long_only_weights", [0.08, 0.10], [[0.04, 0], [0, 0.09]], 4, expected=[17 / 26, 9 / 26], **T),
        fn("Two assets, a short is cut off", "long_only_weights", [0.10, 0.02], [[0.04, 0], [0, 0.04]], 1, expected=[1.0, 0.0], **T),
        fn("Edge of entering (degenerate)", "long_only_weights", [0.06, 0.02], [[0.04, 0], [0, 0.04]], 1, expected=[1.0, 0.0], **T),
        fn("One asset", "long_only_weights", [0.03], [[0.04]], 2, expected=[1.0], **T),
        fn("Five assets, moderate risk aversion", "long_only_weights", MU5, C5, 3, **T),
        fn("Five assets, almost risk neutral", "long_only_weights", MU5, C5, 0.01, **T),
        fn("Five assets, very risk averse", "long_only_weights", MU5, C5, 1000, **T),
        fn("Equal expected returns: long-only minimum variance", "long_only_weights", [0.05] * 5, C5, 2, **T),
    ]
    t += [
        fn("Eight assets, negative correlations", "long_only_weights", [round(rng.uniform(0.0, 0.12), 4) for _ in range(8)],
           _cov(rng, 8, -0.8, 0.8), 2.5, hidden=True, **T),
        fn("Eight assets, strong common factor", "long_only_weights", [round(rng.uniform(0.0, 0.12), 4) for _ in range(8)],
           _cov(rng, 8, 0.5, 1.0), 5, hidden=True, **T),
        fn("Six assets, negative expected returns", "long_only_weights", [round(rng.uniform(-0.1, -0.01), 4) for _ in range(6)],
           _cov(rng, 6), 1.5, hidden=True, **T),
        fn("Seven assets, low risk aversion", "long_only_weights", [round(rng.uniform(0.0, 0.2), 4) for _ in range(7)],
           _cov(rng, 7), 0.3, hidden=True, **T),
    ]
    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: a short is cut off", "kkt_multipliers", [0.10, 0.02], [[0.04, 0], [0, 0.04]], 1,
           expected={"budget": 0.06, "bounds": [0.0, 0.04]}, **F, **T),
        # interior: lambda = mu_i - g (S w)_i = 0.08 - 4 * 0.04 * 17/26 for both assets
        fn("Follow-up: nothing binds", "kkt_multipliers", [0.08, 0.10], [[0.04, 0], [0, 0.09]], 4,
           expected={"budget": 0.08 - 0.16 * 17 / 26, "bounds": [0.0, 0.0]}, **F, **T),
        fn("Follow-up: degenerate", "kkt_multipliers", [0.06, 0.02], [[0.04, 0], [0, 0.04]], 1,
           expected={"budget": 0.02, "bounds": [0.0, 0.0]}, **F, **T),
        fn("Follow-up: five assets", "kkt_multipliers", MU5, C5, 3, **F, **T),
        fn("Follow-up: five assets, almost risk neutral", "kkt_multipliers", MU5, C5, 0.01, **F, **T),
        fn("Follow-up: eight assets", "kkt_multipliers", [round(rng.uniform(0.0, 0.12), 4) for _ in range(8)], _cov(rng, 8), 4,
           hidden=True, **F, **T),
    ]
    return t
