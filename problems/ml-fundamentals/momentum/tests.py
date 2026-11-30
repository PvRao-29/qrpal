import math
import random
from engine.spec import fn

T = {"rtol": 1e-6, "atol": 1e-9}                          # an iteration
FU = {"tag": "Follow-up", "rtol": 1e-9}                   # closed forms (default atol 1e-12 covers exact zeros)

ONES = [[1], [1], [1], [1]]                               # with y = [2, 4, 6, 8]: Hessian 1, minimiser 5
SQ = [[1, 2], [3, 4]]
DIAG = [[2, 0], [0, 1]]                                   # Hessian X'X/n = diag(2, 0.5): mu = 0.5, L = 2, kappa = 4
LINE = [[1, 0], [1, 1], [1, 2]]


def _design(rng, n, p, shared=1.0):
    """Random design; `shared` adds a common factor to every column, which raises the condition number."""
    out = []
    for _ in range(n):
        f = shared * rng.uniform(-2, 2)
        out.append([round(f + rng.uniform(-1, 1), 2) for _ in range(p)])
    return out


def _top(X):
    """Largest eigenvalue of X'X/n by power iteration. Only used to choose learning rates for the inputs below."""
    n, p = len(X), len(X[0])
    H = [[sum(r[i] * r[j] for r in X) / n for j in range(p)] for i in range(p)]
    v = [1.0] * p
    for _ in range(500):
        w = [sum(H[i][j] * v[j] for j in range(p)) for i in range(p)]
        top = math.sqrt(sum(x * x for x in w))
        v = [x / top for x in w]
    return top


def tests():
    rng = random.Random(163)
    t = [
        fn("No momentum is plain gradient descent", "heavy_ball", SQ, [1, 2], 0.1, 0, 1, expected=[0.35, 0.5], **T),
        fn("Estimating a mean: the first step lands on it", "heavy_ball", ONES, [2, 4, 6, 8], 1, 0.25, 1, expected=[5.0], **T),
        fn("Estimating a mean: the velocity carries it past", "heavy_ball", ONES, [2, 4, 6, 8], 1, 0.25, 2, expected=[6.25], **T),
        fn("Estimating a mean: three steps", "heavy_ball", ONES, [2, 4, 6, 8], 1, 0.25, 3, expected=[5.3125], **T),
        fn("Zero steps", "heavy_ball", SQ, [1, 2], 0.1, 0.9, 0, expected=[0.0, 0.0], **T),
        # diag(2, 0.5) at the optimal lr = 8/9, beta = 1/9: errors -(1 + 4k/3)(-1/3)^k and -(1 + 2k/3)(1/3)^k
        fn("Optimal settings on a diagonal quadratic, two steps", "heavy_ball", DIAG, [2, 1], 8 / 9, 1 / 9, 2, expected=[16 / 27, 20 / 27], **T),
        fn("Optimal settings on a diagonal quadratic, ten steps", "heavy_ball", DIAG, [2, 1], 8 / 9, 1 / 9, 10,
           expected=[1 - (43 / 3) / 3 ** 10, 1 - (23 / 3) / 3 ** 10], **T),
        fn("Many steps reach least squares", "heavy_ball", LINE, [1, 2, 4], 0.5, 0.5, 400, expected=[5 / 6, 1.5], **T),
        fn("Best settings for kappa = 4", "optimal_heavy_ball", 1, 4, expected=[4 / 9, 1 / 9, 1 / 3], **FU),
        fn("Best settings for kappa = 100", "optimal_heavy_ball", 1, 100, expected=[4 / 121, 81 / 121, 9 / 11], **FU),
        fn("Best settings scale with the curvature", "optimal_heavy_ball", 0.5, 2, expected=[8 / 9, 1 / 9, 1 / 3], **FU),
        fn("kappa = 1 needs no momentum", "optimal_heavy_ball", 2, 2, expected=[0.5, 0.0, 0.0], **FU),
        fn("Steps for kappa = 4", "gd_vs_momentum_steps", 1, 4, 0.001,
           expected=[math.log(0.001) / math.log(0.6), math.log(0.001) / math.log(1 / 3)], **FU),
        fn("Steps for kappa = 100", "gd_vs_momentum_steps", 1, 100, 1e-6,
           expected=[math.log(1e-6) / math.log(99 / 101), math.log(1e-6) / math.log(9 / 11)], **FU),
    ]
    for i, (frac, beta, steps) in enumerate([(0.4, 0.5, 12), (0.9, 0.9, 40), (1.5, 0.8, 25)]):
        n, p = rng.randint(6, 12), rng.randint(2, 4)
        X = _design(rng, n, p, shared=0.5)
        y = [round(rng.uniform(-5, 5), 2) for _ in range(n)]
        t.append(fn(f"Random design #{i + 1}", "heavy_ball", X, y, round(frac * 2 / _top(X), 4), beta, steps, hidden=True, **T))
    X = _design(rng, 8, 3)
    t.append(fn("Random design, step too large: it diverges", "heavy_ball", X, [round(rng.uniform(-5, 5), 2) for _ in range(8)],
                round(2.6 * 2 / _top(X), 4), 0.2, 12, hidden=True, **T))
    for i in range(3):
        mu = round(10 ** rng.uniform(-2, 1), 3)
        L = round(mu * 10 ** rng.uniform(0.05, 4), 3)
        t.append(fn(f"Best settings: random mu and L #{i + 1}", "optimal_heavy_ball", mu, L, hidden=True, **FU))
    for i in range(3):
        mu = round(10 ** rng.uniform(-2, 1), 3)
        L = round(mu * 10 ** rng.uniform(0.05, 4), 3)
        eps = round(10 ** rng.uniform(-8, -1), 9)
        t.append(fn(f"Steps: random mu, L and eps #{i + 1}", "gd_vs_momentum_steps", mu, L, eps, hidden=True, **FU))
    return t
