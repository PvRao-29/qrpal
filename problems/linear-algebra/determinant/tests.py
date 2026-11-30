import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}


def _ints(rng, n, lo=-9, hi=9):
    return [[rng.randint(lo, hi) for _ in range(n)] for _ in range(n)]


def tests():
    rng = random.Random(31)
    F = {"tag": "Follow-up"}
    t = [
        fn("Area of a parallelogram", "det", [[1, 3], [3, 2]], expected=-7.0, **T),
        fn("One by one", "det", [[5]], expected=5.0, **T),
        fn("Identity", "det", [[1, 0, 0], [0, 1, 0], [0, 0, 1]], expected=1.0, **T),
        fn("A row swap flips the sign", "det", [[0, 1], [1, 0]], expected=-1.0, **T),
        fn("Triangular: product of the diagonal", "det", [[2, 7, 1], [0, 3, 5], [0, 0, 4]], expected=24.0, **T),
        fn("Dependent rows", "det", [[1, 2, 3], [4, 5, 6], [7, 8, 9]], expected=0.0, **T),
        fn("Second-difference matrix", "det", [[2, -1, 0], [-1, 2, -1], [0, -1, 2]], expected=4.0, **T),
        fn("Halve every entry of the last one", "det", [[1, -0.5, 0], [-0.5, 1, -0.5], [0, -0.5, 1]], expected=0.5, **T),
        fn("Zeros on the diagonal", "det", [[0, 2, 1, 0], [1, 0, 0, 3], [0, 0, 2, 1], [4, 1, 0, 0]], expected=47.0, **T),
        fn("Follow-up: two by two", "det_shifted_ones", 2, 1, 1, expected=3.0, **F, **T),
        fn("Follow-up: n = 1", "det_shifted_ones", 1, 3, 5, expected=8.0, **F, **T),
        fn("Follow-up: equicorrelation, n = 4, rho = 0.5", "det_shifted_ones", 4, 0.5, 0.5, expected=0.3125, **F, **T),
        fn("Follow-up: the singular case a + n b = 0", "det_shifted_ones", 5, 2, -0.4, expected=0.0, **F, **T),
        fn("Follow-up: negative a", "det_shifted_ones", 4, -1, 0.5, expected=-1.0, **F, **T),
    ]
    for n in (5, 7, 8):
        t.append(fn(f"Random integers, n = {n}", "det", _ints(rng, n), hidden=True, **T))
    t.append(fn("Random decimals, n = 6", "det", [[round(rng.uniform(-2, 2), 2) for _ in range(6)] for _ in range(6)], hidden=True, **T))
    perm = rng.sample(range(7), 7)
    t.append(fn("A permutation matrix, n = 7", "det", [[1 if j == perm[i] else 0 for j in range(7)] for i in range(7)], hidden=True, **T))
    t.append(fn("Random integers, n = 12", "det", _ints(rng, 12, -5, 5), hidden=True, **T))
    for i in range(3):
        t.append(fn(f"Follow-up: random n, a, b #{i + 1}", "det_shifted_ones", rng.randint(3, 30),
                    round(rng.uniform(0.3, 1.8), 3), round(rng.uniform(-0.5, 0.5), 3), hidden=True, **F, **T))
    t.append(fn("Follow-up: equicorrelation, n = 3000, rho = 0.001", "det_shifted_ones", 3000, 0.999, 0.001, hidden=True, **F, **T))
    t.append(fn("Follow-up: n = 2500, a just above 1", "det_shifted_ones", 2500, 1.002, -0.0003, hidden=True, **F, **T))
    return t


def scale(n):
    rng = random.Random(n)
    return fn(f"n={n}", "det", [[round(rng.uniform(-1, 1), 3) for _ in range(n)] for _ in range(n)])


SCALE = {"sizes": [20, 30, 40, 60, 80, 120, 160], "label": "n (A is n x n)", "per_op": False}
