import math
import random
from engine.spec import fn

T = {"rtol": 1e-6, "atol": 1e-9}                          # iterative numerics
FU = {"tag": "Follow-up", "rtol": 1e-6}

ONES = [[1], [1], [1], [1]]                               # with y = [2, 4, 6, 8]: estimating a mean of 5
SQ = [[1, 2], [3, 4]]                                     # X'X/n = [[5, 7], [7, 10]]
DIAG = [[2, 0], [0, 1]]                                   # X'X/n = diag(2, 0.5)
LINE = [[1, 0], [1, 1], [1, 2]]


def _design(rng, n, p, shared=1.0):
    """Random design; `shared` adds a common factor to every column, which separates the top eigenvalue of X'X/n."""
    out = []
    for _ in range(n):
        f = shared * rng.uniform(-2, 2)
        out.append([round(f + rng.uniform(-1, 1), 2) for _ in range(p)])
    return out


def _limit(X):
    """2 / lambda_max(X'X/n) by power iteration. Only used to choose learning rates for the inputs below."""
    n, p = len(X), len(X[0])
    H = [[sum(r[i] * r[j] for r in X) / n for j in range(p)] for i in range(p)]
    v = [1.0] * p
    for _ in range(500):
        w = [sum(H[i][j] * v[j] for j in range(p)) for i in range(p)]
        top = math.sqrt(sum(x * x for x in w))
        v = [x / top for x in w]
    return 2 / top


def tests():
    rng = random.Random(61)
    t = [
        fn("One step from zero", "gd", SQ, [1, 2], 0.1, 1, expected=[0.35, 0.5], **T),
        fn("Estimating a mean, three steps", "gd", ONES, [2, 4, 6, 8], 0.5, 3, expected=[4.375], **T),
        fn("Step size right at the limit: it oscillates", "gd", ONES, [2, 4, 6, 8], 2, 5, expected=[10.0], **T),
        fn("Step size past the limit: it blows up", "gd", ONES, [2, 4, 6, 8], 3, 3, expected=[45.0], **T),
        fn("Zero steps", "gd", SQ, [1, 2], 0.1, 0, expected=[0.0, 0.0], **T),
        fn("Many steps reach least squares", "gd", LINE, [1, 2, 4], 0.5, 500, expected=[5 / 6, 1.5], **T),
        fn("Largest stable step: orthogonal columns", "max_stable_lr", DIAG, expected=1.0, **FU),
        fn("Largest stable step: a column of ones", "max_stable_lr", ONES, expected=2.0, **FU),
        fn("Largest stable step: 2 x 2 by the quadratic formula", "max_stable_lr", SQ, expected=2 / (7.5 + math.sqrt(55.25)), **FU),
        fn("Largest stable step: X is all zeros", "max_stable_lr", [[0, 0], [0, 0], [0, 0]], expected=None, tag="Follow-up"),
        fn("Contraction with a cautious step", "contraction_factor", DIAG, 0.5, expected=0.75, **FU),
        fn("Contraction at the best step size", "contraction_factor", DIAG, 0.8, expected=0.6, **FU),
        fn("Contraction factor above one means divergence", "contraction_factor", DIAG, 1.2, expected=1.4, **FU),
    ]
    for i, frac in enumerate([0.4, 0.97]):               # learning rate as a fraction of the stability limit
        n, p = rng.randint(6, 12), rng.randint(2, 4)
        X = _design(rng, n, p, shared=0.5)
        y = [round(rng.uniform(-5, 5), 2) for _ in range(n)]
        t.append(fn(f"Random design #{i + 1}", "gd", X, y, round(frac * _limit(X), 4), rng.randint(5, 40), hidden=True, **T))
    X = _design(rng, 8, 3)
    t.append(fn("Random design, step too large", "gd", X, [round(rng.uniform(-5, 5), 2) for _ in range(8)],
                round(1.3 * _limit(X), 4), 12, hidden=True, **T))
    t.append(fn("Largest stable step: random design #1", "max_stable_lr", _design(rng, 9, 4), hidden=True, **FU))
    t.append(fn("Largest stable step: random design #2", "max_stable_lr", _design(rng, 12, 3, shared=0.4), hidden=True, **FU))
    for i, frac in enumerate([0.45, 0.93]):              # below and above the best step 2 / (lambda_min + lambda_max)
        X = _design(rng, 12, 2 + i, shared=0.0)
        t.append(fn(f"Contraction factor: random design #{i + 1}", "contraction_factor", X, round(frac * _limit(X), 4), hidden=True, **FU))
    return t
