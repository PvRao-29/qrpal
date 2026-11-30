import math
import random
from engine.spec import fn

U = {"rtol": 1e-10, "atol": 1e-12}
M = {"rtol": 1e-6, "atol": 1e-6}
F = {"tag": "Follow-up"}


def _spd(rng, n, lo, hi):
    """A symmetric positive definite matrix with eigenvalues 10^lo .. 10^hi, entries rounded to 6 decimals."""
    Q = []
    for _ in range(n):
        v = [rng.gauss(0, 1) for _ in range(n)]
        for q in Q:
            d = sum(a * b for a, b in zip(v, q))
            v = [a - d * b for a, b in zip(v, q)]
        nv = math.sqrt(sum(a * a for a in v))
        Q.append([a / nv for a in v])
    ev = [10 ** (lo + (hi - lo) * k / (n - 1)) for k in range(n)]
    return [[round(sum(Q[k][i] * ev[k] * Q[k][j] for k in range(n)), 6) for j in range(n)] for i in range(n)]


def _logistic_data(rng, m, n, scale):
    w = [rng.gauss(0, 1) for _ in range(n)]
    X = [[round(rng.gauss(0, scale), 3) for _ in range(n)] for _ in range(m)]
    y = [1 if rng.random() < 1 / (1 + math.exp(-max(-30, min(30, sum(a * b for a, b in zip(r, w)) / scale)))) else 0
         for r in X]
    return X, y


def tests():
    rng = random.Random(518)
    t = [
        # H = I, s = e1, y = 2 e1: the curvature along e1 is 2, so the inverse becomes 1/2 there and stays 1 elsewhere
        fn("Update: one curved direction", "bfgs_update", [[1.0, 0.0], [0.0, 1.0]], [1.0, 0.0], [2.0, 0.0],
           expected=[[0.5, 0.0], [0.0, 1.0]], **U),
        fn("Update: negative curvature is refused", "bfgs_update", [[1.0, 0.0], [0.0, 1.0]], [1.0, 0.0], [-1.0, 0.5],
           expected=None),
        fn("Update: a general step", "bfgs_update", [[2.0, 0.5], [0.5, 1.0]], [0.3, -0.2], [0.5, 0.1], **U),
        fn("Classic Rosenbrock", "bfgs_minimise", {"kind": "rosenbrock", "a": 1.0, "b": 100.0}, [-1.2, 1.0],
           expected=[1.0, 1.0], **M),
        fn("Rosenbrock with a = -0.5", "bfgs_minimise", {"kind": "rosenbrock", "a": -0.5, "b": 10.0}, [2.0, 2.0],
           expected=[-0.5, 0.25], **M),
        fn("A diagonal quadratic", "bfgs_minimise", {"kind": "quadratic", "A": [[4.0, 0.0], [0.0, 0.5]], "b": [2.0, -1.0]},
           [0.0, 0.0], expected=[0.5, -2.0], **M),
        fn("A small logistic regression", "bfgs_minimise",
           {"kind": "logistic", "X": [[1.0, 0.5], [1.0, -1.0], [1.0, 2.0], [1.0, 0.0]], "y": [1, 0, 1, 0], "lam": 0.1},
           [0.0, 0.0], **M),
    ]
    H3 = _spd(rng, 3, -0.5, 0.5)
    t.append(fn("Hidden: update in three dimensions", "bfgs_update", H3, [round(rng.gauss(0, 1), 3) for _ in range(3)],
                [0.7, 0.2, -0.1], hidden=True, **U))
    H5 = _spd(rng, 5, -1, 1)
    s5 = [round(rng.gauss(0, 1), 3) for _ in range(5)]
    t.append(fn("Hidden: update in five dimensions", "bfgs_update", H5, s5, [v * 1.5 + 0.1 for v in s5], hidden=True, **U))
    A = _spd(rng, 20, -2, 3)
    t.append(fn("Hidden: an ill-conditioned quadratic in 20 dimensions", "bfgs_minimise",
                {"kind": "quadratic", "A": A, "b": [round(rng.gauss(0, 1), 3) for _ in range(20)]}, [0.0] * 20, hidden=True, **M))
    A = _spd(rng, 8, -1, 1)
    t.append(fn("Hidden: a well-conditioned quadratic", "bfgs_minimise",
                {"kind": "quadratic", "A": A, "b": [round(rng.gauss(0, 1), 3) for _ in range(8)]}, [1.0] * 8, hidden=True, **M))
    t.append(fn("Hidden: Rosenbrock from far away", "bfgs_minimise", {"kind": "rosenbrock", "a": 2.0, "b": 50.0}, [-3.0, -4.0],
                hidden=True, **M))
    X, y = _logistic_data(rng, 60, 3, 1.0)
    t.append(fn("Hidden: logistic regression, 60 rows", "bfgs_minimise", {"kind": "logistic", "X": X, "y": y, "lam": 0.5},
                [0.0, 0.0, 0.0], hidden=True, **M))
    X, y = _logistic_data(rng, 40, 2, 300.0)
    # raw features in the hundreds and a start at w = 1: log(1 + e^z) overflows for z > 709 unless computed stably
    t.append(fn("Hidden: logistic regression, unscaled features", "bfgs_minimise",
                {"kind": "logistic", "X": X, "y": y, "lam": 1.0}, [1.0, 1.0], hidden=True, **M))
    return t
