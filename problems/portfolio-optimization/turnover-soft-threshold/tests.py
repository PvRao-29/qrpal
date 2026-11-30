import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-11}
C3 = [[0.04, 0.018, 0.0], [0.018, 0.0225, -0.006], [0.0, -0.006, 0.01]]
W3, MU3 = [0.2, 0.3, 0.1], [0.06, 0.03, 0.02]


def _cov(rng, n, lo=-0.5, hi=0.9):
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
    rng = random.Random(9709)
    t = [
        fn("Diagonal: worked example", "rebalance_diagonal", [0, 0], [0.05, 0.02], [0.04, 0.04], 2.5, 0.03, expected=[0.2, 0.0], **T),
        fn("Diagonal: no penalty, go to the targets", "rebalance_diagonal", [0.3, -0.1], [0.05, 0.02], [0.04, 0.04], 2.5, 0.0,
           expected=[0.5, 0.2], **T),
        # targets 0.5 and 0.2, shifts 0.3: from 1.0 sell to 0.8; from -0.5 buy to -0.1
        fn("Diagonal: selling and buying", "rebalance_diagonal", [1.0, -0.5], [0.05, 0.02], [0.04, 0.04], 2.5, 0.03,
           expected=[0.8, -0.1], **T),
        fn("Diagonal: penalty too large to trade", "rebalance_diagonal", [0.4, 0.1], [0.05, 0.02], [0.04, 0.04], 2.5, 1.0,
           expected=[0.4, 0.1], **T),
        fn("Threshold: worked example", "no_trade_threshold", W3, MU3, C3, 3, expected=0.0224, **T),
        fn("Threshold: already at the frictionless optimum", "no_trade_threshold", [0.5, 0.2], [0.05, 0.02], [[0.04, 0], [0, 0.04]], 2.5,
           expected=0.0, **T),
    ]
    n = 40
    t += [
        fn("Diagonal: forty assets", "rebalance_diagonal", [round(rng.uniform(-0.5, 0.5), 3) for _ in range(n)],
           [round(rng.uniform(-0.05, 0.1), 4) for _ in range(n)], [round(rng.uniform(0.01, 0.2), 4) for _ in range(n)], 3.0, 0.004,
           hidden=True, **T),
        fn("Threshold: six assets", "no_trade_threshold", [round(rng.uniform(-0.3, 0.6), 3) for _ in range(6)],
           [round(rng.uniform(-0.02, 0.1), 4) for _ in range(6)], _cov(rng, 6), 2.0, hidden=True, **T),
    ]
    P = {"tag": "Part 2"}
    C6a, C6b = _cov(rng, 6), _cov(rng, 6, 0.4, 1.0)
    t += [
        fn("Correlated: no penalty", "rebalance_l1", W3, MU3, C3, 3, 0.0, **P, **T),
        fn("Correlated: worked example", "rebalance_l1", W3, MU3, C3, 3, 0.01, **P, **T),
        fn("Correlated: only one asset trades", "rebalance_l1", W3, MU3, C3, 3, 0.02, **P, **T),
        fn("Correlated: above the threshold", "rebalance_l1", W3, MU3, C3, 3, 0.03, expected=W3, **P, **T),
        fn("Correlated: exactly at the threshold", "rebalance_l1", W3, MU3, C3, 3, 0.0224, expected=W3, **P, **T),
        fn("Diagonal matrix through the general solver", "rebalance_l1", [1.0, -0.5], [0.05, 0.02], [[0.04, 0], [0, 0.04]], 2.5, 0.03,
           expected=[0.8, -0.1], **P, **T),
        fn("One asset", "rebalance_l1", [0.0], [0.05], [[0.04]], 2.5, 0.01, expected=[0.4], **P, **T),
        fn("Six assets, mixed correlations", "rebalance_l1", [round(rng.uniform(-0.3, 0.6), 3) for _ in range(6)],
           [round(rng.uniform(-0.02, 0.1), 4) for _ in range(6)], C6a, 2.0, 0.006, hidden=True, **P, **T),
        fn("Six assets, strong common factor", "rebalance_l1", [round(rng.uniform(0.0, 0.3), 3) for _ in range(6)],
           [round(rng.uniform(0.0, 0.1), 4) for _ in range(6)], C6b, 4.0, 0.003, hidden=True, **P, **T),
        fn("Five assets, small penalty", "rebalance_l1", [0.0] * 5, [round(rng.uniform(-0.05, 0.1), 4) for _ in range(5)],
           _cov(rng, 5), 1.0, 0.0005, hidden=True, **P, **T),
    ]
    return t
