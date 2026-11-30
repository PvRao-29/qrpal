import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
EX = [[0.04, 0.006, 0.018, 0.0], [0.006, 0.09, 0.0, 0.06], [0.018, 0.0, 0.01, 0.0], [0.0, 0.06, 0.0, 0.0625]]
V1, V2 = 0.01376, 245.25 / 3721          # inverse-variance variances of {0, 2} and {1, 3}, by hand
A = V2 / (V1 + V2)
EX_W = [A * 0.2, (1 - A) * 25 / 61, A * 0.8, (1 - A) * 36 / 61]


def _sector_cov(rng, sizes, within, between):
    labels = [s for s, k in enumerate(sizes) for _ in range(k)]
    order = list(range(len(labels)))
    rng.shuffle(order)
    labels = [labels[i] for i in order]
    n = len(labels)
    vol = [round(rng.uniform(0.1, 0.4), 2) for _ in range(n)]
    c = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i == j:
                r = 1.0
            elif labels[i] == labels[j]:
                r = within + rng.uniform(-0.05, 0.05)
            else:
                r = between + rng.uniform(-0.05, 0.05)
            c[i][j] = r
    for i in range(n):
        for j in range(i + 1, n):
            c[j][i] = c[i][j]
    return [[round(vol[i] * vol[j] * c[i][j], 6) for j in range(n)] for i in range(n)]


def _factor_cov(rng, n):
    vol = [rng.uniform(0.1, 0.4) for _ in range(n)]
    A_ = [[rng.uniform(-0.6, 0.9) for _ in range(3)] for _ in range(n)]
    spec = [rng.uniform(0.3, 0.6) for _ in range(n)]
    c = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            if i == j:
                r = 1.0
            else:
                r = sum(A_[i][k] * A_[j][k] for k in range(3)) / math.sqrt(
                    (sum(x * x for x in A_[i]) + spec[i] ** 2) * (sum(x * x for x in A_[j]) + spec[j] ** 2))
            c[i][j] = c[j][i] = round(vol[i] * vol[j] * r, 6)
    return c


def tests():
    rng = random.Random(9711)
    EQ = [[0.04 if i == j else 0.02 for j in range(4)] for i in range(4)]                  # all correlations 0.5
    PAIRS = [[0.04 if i == j else (0.024 if {i, j} in ({0, 3}, {1, 2}) else 0.008) for j in range(4)] for i in range(4)]
    D5 = [0.01, 0.04, 0.0225, 0.09, 0.0025]
    DIAG = [[D5[i] if i == j else 0.0 for j in range(5)] for i in range(5)]
    COPY = [[0.0625, 0.0625, 0.025], [0.0625, 0.0625, 0.025], [0.025, 0.025, 0.25]]     # vols 0.25, 0.25, 0.5: exact in binary
    t = [
        fn("Merges: worked example", "hierarchical_merges", EX,
           expected=[[0, 2, math.sqrt(0.05)], [1, 3, math.sqrt(0.1)], [0, 1, math.sqrt(0.45)]], **T),
        fn("Order: worked example", "hrp_order", EX, expected=[0, 2, 1, 3]),
        fn("Merges: every pair tied", "hierarchical_merges", EQ,
           expected=[[0, 1, 0.5], [0, 2, 0.5], [0, 3, 0.5]], **T),
        fn("Merges: two tied pairs", "hierarchical_merges", PAIRS,
           expected=[[0, 3, math.sqrt(0.2)], [1, 2, math.sqrt(0.2)], [0, 1, math.sqrt(0.4)]], **T),
        fn("Order: two tied pairs", "hrp_order", PAIRS, expected=[0, 3, 1, 2]),
        fn("Order: uncorrelated assets keep their order", "hrp_order", DIAG, expected=[0, 1, 2, 3, 4]),
        fn("Merges: a copied asset is at distance zero", "hierarchical_merges", COPY, **T),
        fn("Merges: one asset", "hierarchical_merges", [[0.04]], expected=[]),
        fn("Order: negative correlation is far away", "hrp_order",
           [[0.04, -0.03, 0.01], [-0.03, 0.0625, 0.02], [0.01, 0.02, 0.09]], **T),
    ]
    S16 = _sector_cov(rng, [5, 4, 4, 3], 0.7, 0.15)
    F12 = _factor_cov(rng, 12)
    t += [
        fn("Order: four sectors, shuffled", "hrp_order", S16, hidden=True),
        fn("Merges: four sectors, shuffled", "hierarchical_merges", S16, hidden=True, **T),
        fn("Order: twelve assets, three factors", "hrp_order", F12, hidden=True),
        fn("Merges: twenty assets", "hierarchical_merges", _factor_cov(rng, 20), hidden=True, **T),
    ]
    P = {"tag": "Part 2"}
    t += [
        fn("Weights: worked example", "hrp_weights", EX, expected=EX_W, **P, **T),
        fn("Weights: uncorrelated assets get inverse variance", "hrp_weights", DIAG,
           expected=[(1 / v) / sum(1 / x for x in D5) for v in D5], **P, **T),
        fn("Weights: symmetric assets", "hrp_weights", EQ, expected=[0.25] * 4, **P, **T),
        # two assets: V1 = s1^2, V2 = s2^2, so inverse variance whatever the correlation
        fn("Weights: two assets", "hrp_weights", [[0.04, 0.03], [0.03, 0.09]], expected=[0.09 / 0.13, 0.04 / 0.13], **P, **T),
        fn("Weights: one asset", "hrp_weights", [[0.04]], expected=[1.0], **P, **T),
        fn("Weights: a copied asset", "hrp_weights", COPY, **P, **T),
        fn("Weights: odd split of five", "hrp_weights", [[0.04, 0.012, 0.0, 0.006, 0.01], [0.012, 0.09, 0.018, 0.0, 0.02],
           [0.0, 0.018, 0.0225, -0.004, 0.0], [0.006, 0.0, -0.004, 0.0625, 0.015], [0.01, 0.02, 0.0, 0.015, 0.16]], **P, **T),
        fn("Weights: four sectors, shuffled", "hrp_weights", S16, hidden=True, **P, **T),
        fn("Weights: twelve assets, three factors", "hrp_weights", F12, hidden=True, **P, **T),
        fn("Weights: seven assets in two blocks", "hrp_weights", _sector_cov(rng, [4, 3], 0.8, -0.1), hidden=True, **P, **T),
    ]
    return t
