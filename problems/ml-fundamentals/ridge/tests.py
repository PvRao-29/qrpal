import random
from engine.spec import fn

T = {"rtol": 1e-9}
FU = {"tag": "Follow-up", "rtol": 1e-9}

ROT = [[0.6, -0.8], [0.8, 0.6]]          # orthonormal columns
LINE = [[1, 0], [1, 1], [1, 2]]          # a column of ones and a trend
DUP = [[1, 1], [2, 2], [3, 3]]           # the same column twice
ONE = [[1], [2], [3]]
WIDE = [[1, 2, 3]]                       # one observation, three columns


def _design(rng, n, p):
    return [[round(rng.uniform(-2, 2), 2) for _ in range(p)] for _ in range(n)]


def _target(rng, n):
    return [round(rng.uniform(-5, 5), 2) for _ in range(n)]


def _lam(rng):
    return round(10 ** rng.uniform(-1.5, 1.3), 3)      # 0.03 .. 20, spread evenly on a log scale


def tests():
    rng = random.Random(43)
    t = [
        fn("Orthonormal columns", "ridge", ROT, [1, 2], 1, expected=[1.1, 0.2], **T),
        fn("lam = 0 is ordinary least squares", "ridge", LINE, [1, 2, 4], 0, expected=[5 / 6, 1.5], **T),
        fn("Same data with lam = 1", "ridge", LINE, [1, 2, 4], 1, expected=[0.8, 19 / 15], **T),
        fn("One column", "ridge", ONE, [2, 4, 6], 14, expected=[1.0], **T),
        fn("Duplicated column", "ridge", DUP, [2, 4, 6], 14, expected=[2 / 3, 2 / 3], **T),
        fn("More columns than rows", "ridge", WIDE, [14], 14, expected=[0.5, 1.0, 1.5], **T),
        fn("Three predictors", "ridge", [[1.2, -0.5, 0.3], [0.4, 1.1, -0.7], [-0.9, 0.2, 1.5], [0.6, -1.3, 0.8], [-0.2, 0.7, -1.1]],
           [1.0, -0.5, 2.0, 0.3, -1.2], 0.5, **T),
        fn("df: orthonormal columns", "ridge_df", ROT, 1, expected=1.0, **FU),
        fn("df: lam = 0 counts the columns", "ridge_df", LINE, 0, expected=2.0, **FU),
        fn("df: same data with lam = 1", "ridge_df", LINE, 1, expected=4 / 3, **FU),
        fn("df: duplicated column", "ridge_df", DUP, 14, expected=2 / 3, **FU),
    ]
    for i in range(3):
        n, p = rng.randint(5, 12), rng.randint(2, 5)
        t.append(fn(f"Random design #{i + 1}", "ridge", _design(rng, n, p), _target(rng, n), _lam(rng), hidden=True, **T))
    t.append(fn("Random design, lam = 0", "ridge", _design(rng, 10, 3), _target(rng, 10), 0, hidden=True, **T))
    t.append(fn("Random wide design", "ridge", _design(rng, 3, 5), _target(rng, 3), round(rng.uniform(0.5, 5), 3), hidden=True, **T))
    for i in range(3):
        n, p = rng.randint(5, 12), rng.randint(2, 5)
        t.append(fn(f"df: random design #{i + 1}", "ridge_df", _design(rng, n, p), _lam(rng), hidden=True, **FU))
    t.append(fn("df: random wide design", "ridge_df", _design(rng, 3, 5), round(rng.uniform(0.5, 5), 3), hidden=True, **FU))
    return t
