import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}
FU = {"tag": "Follow-up", "rtol": 1e-9}

TRAIN = [[1, 10], [2, 10], [3, 10]]              # the second column is constant
SCALER = [[2.0, 10.0], [1.0, 0.0]]               # fit_scaler(TRAIN)


def _matrix(rng, n, p, const=None):
    """n rows of p features on very different scales; column `const` (if given) is a constant integer."""
    scales = [10 ** rng.randint(-2, 2) for _ in range(p)]
    shifts = [rng.randint(-3, 3) for _ in range(p)]
    X = [[round(sh * sc + sc * rng.gauss(0, 1), 3) for sh, sc in zip(shifts, scales)] for _ in range(n)]
    if const is not None:
        for row in X:
            row[const] = 7
    return X


def tests():
    rng = random.Random(127)
    t = [
        fn("Fit: the example", "fit_scaler", TRAIN, expected=SCALER, **T),
        fn("Fit: two rows", "fit_scaler", [[0, 4], [2, 8]], expected=[[1.0, 6.0], [math.sqrt(2), math.sqrt(8)]], **T),
        fn("Fit: sample, not population, standard deviation", "fit_scaler", [[2], [4], [4], [4], [5], [5], [7], [9]],
           expected=[[5.0], [math.sqrt(32 / 7)]], **T),
        fn("Transform the training rows", "transform", TRAIN, SCALER, expected=[[-1.0, 0.0], [0.0, 0.0], [1.0, 0.0]], **T),
        fn("Transform new rows with the old statistics", "transform", [[4, 12], [2, 10]], SCALER,
           expected=[[2.0, 0.0], [0.0, 0.0]], **T),
        fn("Transform uses the scaler it is given", "transform", [[5, 1], [1, 2]], [[1, 1], [2, 0.5]],
           expected=[[2.0, 0.0], [0.0, 2.0]], **T),
        fn("Leak: an outlier in the test set", "leak_gap", [[1], [2], [3]], [[10]], expected=[8 - 6 / math.sqrt(50 / 3)], **FU),
        fn("Leak: a test row at the training mean", "leak_gap", [[1], [2], [3]], [[2]], expected=[0.0], **FU),
        fn("Leak: every test row is pooled, the first is scored", "leak_gap", [[0], [2]], [[4], [6]],
           expected=[3 / math.sqrt(2) - math.sqrt(3 / 20)], **FU),
        fn("Leak: a column that is constant in training only", "leak_gap", [[1, 5], [3, 5]], [[2, 7]],
           expected=[0.0, -2 / math.sqrt(3)], **FU),
    ]
    t.append(fn("Random fit #1", "fit_scaler", _matrix(rng, 8, 3), hidden=True, **T))
    t.append(fn("Random fit #2 (with a constant column)", "fit_scaler", _matrix(rng, 20, 5, const=2), hidden=True, **T))
    X = _matrix(rng, 12, 4)
    means = [round(sum(r[j] for r in X) / 12 + rng.uniform(-0.5, 0.5), 3) for j in range(4)]
    sds = [round(rng.uniform(0.5, 3), 3) for _ in range(4)]
    t.append(fn("Random transform with stored statistics #1", "transform", X, [means, sds], hidden=True, **T))
    X = _matrix(rng, 6, 3)
    t.append(fn("Random transform with stored statistics #2 (one sd is zero)", "transform", X,
                [[round(rng.uniform(-1, 1), 3) for _ in range(3)], [round(rng.uniform(0.5, 3), 3), 0.0, round(rng.uniform(0.5, 3), 3)]],
                hidden=True, **T))
    for i, (n_train, n_test, p, shift) in enumerate([(10, 4, 3, 0.0), (30, 10, 4, 2.5), (6, 6, 2, -4.0)]):
        both = _matrix(rng, n_train + n_test, p)
        train, test = both[:n_train], both[n_train:]
        sd0 = math.sqrt(sum((r[0] - sum(q[0] for q in train) / n_train) ** 2 for r in train) / (n_train - 1))
        test[0][0] = round(test[0][0] + shift * sd0, 3)          # push the scored row away from the training data
        t.append(fn(f"Random leak #{i + 1}", "leak_gap", train, test, hidden=True, **FU))
    return t
