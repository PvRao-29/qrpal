import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}


def _ints(rng, m, n, lo=-9, hi=9):
    return [[rng.randint(lo, hi) for _ in range(n)] for _ in range(m)]


def _decs(rng, m, n):
    return [[round(rng.uniform(-5, 5), 2) for _ in range(n)] for _ in range(m)]


def _dependent(rng, n):
    """An n x n integer matrix whose last row is a combination of the first two: exactly singular."""
    A = _ints(rng, n - 1, n, -5, 5)
    A.append([2 * a - 3 * b for a, b in zip(A[0], A[1])])
    return A


def tests():
    rng = random.Random(1213)
    F = {"tag": "Follow-up"}
    K = [[4, -5], [-2, 3]]
    t = [
        fn("Two equations, two unknowns", "solve", K, [-13, 9], expected=[3.0, 5.0], **T),
        fn("One equation", "solve", [[4]], [2], expected=[0.5], **T),
        fn("Already triangular: back substitution only", "solve", [[2, 1, 1], [0, 3, 1], [0, 0, 4]], [6, 8, 8], expected=[1.0, 2.0, 2.0], **T),
        fn("A zero in the pivot position", "solve", [[0, 1], [1, 0]], [2, 3], expected=[3.0, 2.0], **T),
        fn("Three equations", "solve", [[2, 1, -1], [-3, -1, 2], [-2, 1, 2]], [8, -11, -3], expected=[2.0, 3.0, -1.0], **T),
        fn("A zero pivot appears half way", "solve", [[1, 2, 3], [2, 4, 5], [1, 3, 4]], [6, 11, 8], expected=[1.0, 1.0, 1.0], **T),
        fn("Singular: the equations contradict each other", "solve", [[1, 2], [2, 4]], [3, 7], expected=None),
        fn("Singular: infinitely many solutions is not a unique one", "solve", [[1, 2], [2, 4]], [3, 6], expected=None),
        fn("Singular three by three", "solve", [[1, 2, 3], [4, 5, 6], [7, 8, 9]], [1, 2, 3], expected=None),
        fn("Follow-up: inverse of a 2 x 2", "inverse", [[4, 7], [2, 6]], expected=[[0.6, -0.7], [-0.2, 0.4]], **F, **T),
        fn("Follow-up: inverse of a diagonal matrix", "inverse", [[2, 0], [0, 4]], expected=[[0.5, 0.0], [0.0, 0.25]], **F, **T),
        fn("Follow-up: a swap is its own inverse", "inverse", [[0, 1], [1, 0]], expected=[[0.0, 1.0], [1.0, 0.0]], **F, **T),
        fn("Follow-up: no inverse", "inverse", [[1, 2], [2, 4]], expected=None, **F),
        fn("Follow-up: three right-hand sides at once", "solve_many", K, [[-13, 1, 0], [9, 0, 1]], expected=[[3.0, 1.5, 2.5], [5.0, 1.0, 2.0]], **F, **T),
        fn("Follow-up: a single column", "solve_many", [[2, 0], [0, 4]], [[2], [4]], expected=[[1.0], [1.0]], **F, **T),
        fn("Follow-up: singular, several right-hand sides", "solve_many", [[1, 2], [2, 4]], [[3, 0], [6, 0]], expected=None, **F),
    ]
    for n in (5, 8):
        t.append(fn(f"Random integers, n = {n}", "solve", _ints(rng, n, n), [rng.randint(-20, 20) for _ in range(n)], hidden=True, **T))
    t.append(fn("Random decimals, n = 6", "solve", _decs(rng, 6, 6), [round(rng.uniform(-10, 10), 1) for _ in range(6)], hidden=True, **T))
    Z = _ints(rng, 5, 5)
    Z[0][0] = 0
    Z[1][1] = 0
    t.append(fn("Zeros on the diagonal, n = 5", "solve", Z, [rng.randint(-20, 20) for _ in range(5)], hidden=True, **T))
    t.append(fn("Singular with decimals", "solve", [[0.1, 0.2, 0.3], [0.4, 0.5, 0.6], [0.7, 0.8, 0.9]], [1, 1, 1], expected=None, hidden=True))
    t.append(fn("Singular: one row is a combination of two others, n = 6", "solve", _dependent(rng, 6), [rng.randint(-9, 9) for _ in range(6)], expected=None, hidden=True))
    for n in (4, 7):
        t.append(fn(f"Follow-up: random inverse, n = {n}", "inverse", _ints(rng, n, n), hidden=True, **F, **T))
    t.append(fn("Follow-up: singular, n = 5", "inverse", _dependent(rng, 5), expected=None, hidden=True, **F))
    t.append(fn("Follow-up: random, n = 5 with 3 right-hand sides", "solve_many", _ints(rng, 5, 5), _ints(rng, 5, 3, -20, 20), hidden=True, **F, **T))
    t.append(fn("Follow-up: random decimals, n = 8 with 2 right-hand sides", "solve_many", _decs(rng, 8, 8), _decs(rng, 8, 2), hidden=True, **F, **T))
    return t
