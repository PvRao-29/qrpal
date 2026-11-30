import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}
FU = {"tag": "Follow-up", "rtol": 1e-9}

LINE = [[0], [1], [2], [3]]
LINE_Y = [1, 3, 2, 7]
PLANE = [[0, 0], [3, 4], [1, 1], [6, 8]]
TWO = [[0], [1]]


def _sq(a, b):
    return sum((u - v) ** 2 for u, v in zip(a, b))


def _cloud(rng, n, d):
    X = [[round(rng.uniform(-3, 3), 2) for _ in range(d)] for _ in range(n)]
    y = [round(sum(row) + rng.gauss(0, 1), 2) for row in X]
    return X, y


def _knn_case(rng, n, d, k):
    """A random cloud and query whose k-th and (k+1)-th neighbours are clearly different distances away,
    so the neighbour set does not depend on rounding."""
    while True:
        X, y = _cloud(rng, n, d)
        x0 = [round(rng.uniform(-2, 2), 2) for _ in range(d)]
        d2 = sorted(_sq(row, x0) for row in X)
        if k == n or d2[k] - d2[k - 1] > 1e-4:
            return X, y, x0, k


def _lattice_case(rng, n, x0, k):
    """Integer points (distances are exact) drawn until the tie rule matters: taking the higher index on ties
    would give a different answer."""
    while True:
        X = [[rng.randint(-2, 2), rng.randint(-2, 2)] for _ in range(n)]
        y = [rng.randint(-9, 9) for _ in range(n)]
        d2 = [_sq(row, x0) for row in X]
        low = sorted(range(n), key=lambda i: (d2[i], i))[:k]
        high = sorted(range(n), key=lambda i: (d2[i], -i))[:k]
        if abs(sum(y[i] for i in low) - sum(y[i] for i in high)) >= 2:
            return X, y, x0, k


def tests():
    rng = random.Random(131)
    t = [
        fn("One neighbour", "knn_predict", LINE, LINE_Y, [1.2], 1, expected=3.0, **T),
        fn("Two neighbours", "knn_predict", LINE, LINE_Y, [1.2], 2, expected=2.5, **T),
        fn("k = n is the mean of y", "knn_predict", LINE, LINE_Y, [1.2], 4, expected=3.25, **T),
        fn("A tie for nearest goes to the lower index", "knn_predict", LINE, LINE_Y, [1.5], 1, expected=3.0, **T),
        fn("A tie for the last place", "knn_predict", LINE, LINE_Y, [1.5], 3, expected=2.0, **T),
        fn("Two features", "knn_predict", PLANE, [10, 20, 30, 40], [2, 2], 2, expected=25.0, **T),
        fn("Query on top of a training row", "knn_predict", [[1, 2], [3, 4]], [5, 6], [3, 4], 1, expected=6.0, **T),
        fn("Identical rows, different targets", "knn_predict", [[1], [1], [1]], [3, 6, 9], [0], 2, expected=4.5, **T),
        fn("Kernel: equal distances", "kernel_predict", TWO, [0, 10], [0.5], 1, expected=5.0, **FU),
        fn("Kernel: weights 1 and exp(-1/2)", "kernel_predict", TWO, [0, 10], [0], 1, expected=10 / (1 + math.sqrt(math.e)), **FU),
        fn("Kernel: two features", "kernel_predict", [[0, 0], [3, 4]], [1, 2], [0, 0], 5, expected=1 + 1 / (1 + math.sqrt(math.e)), **FU),
        fn("Kernel: a tiny bandwidth acts like one neighbour", "kernel_predict", [[0], [1], [2]], [5, 7, 9], [0.9], 0.01, expected=7.0, **FU),
        fn("Kernel: a huge bandwidth approaches the mean of y", "kernel_predict", [[0], [1], [2]], [5, 7, 12], [0], 1000, **FU),
        fn("Kernel: every weight underflows", "kernel_predict", TWO, [0, 10], [100], 1, expected=None, tag="Follow-up"),
    ]
    for i, (n, d, k) in enumerate([(15, 1, 3), (30, 2, 5), (40, 3, 7), (60, 4, 1), (12, 2, 12)]):
        t.append(fn(f"Random cloud #{i + 1} (d = {d}, k = {k})", "knn_predict", *_knn_case(rng, n, d, k), hidden=True, **T))
    # integer lattices: exact ties at the edge of the neighbour set, so the lower-index rule decides who is in
    t.append(fn("Integer lattice with ties, k = 4", "knn_predict", *_lattice_case(rng, 25, [0, 0], 4), hidden=True, **T))
    t.append(fn("Integer lattice with ties, k = 9", "knn_predict", *_lattice_case(rng, 25, [1, -1], 9), hidden=True, **T))
    for i, (n, d, h) in enumerate([(15, 1, 0.5), (30, 3, 1.5), (40, 2, 0.15)]):
        X, y = _cloud(rng, n, d)
        x0 = [round(rng.uniform(-2, 2), 2) for _ in range(d)]
        t.append(fn(f"Kernel: random cloud #{i + 1} (bandwidth {h})", "kernel_predict", X, y, x0, h, hidden=True, **FU))
    X, y = _cloud(rng, 10, 2)
    t.append(fn("Kernel: random cloud, query far away", "kernel_predict", X, y, [40, -40], 0.5, expected=None, hidden=True, tag="Follow-up"))
    return t
