import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}
r2, r3, r6 = math.sqrt(2), math.sqrt(3), math.sqrt(6)


def _ints(rng, m, n, lo=-6, hi=6):
    return [[rng.randint(lo, hi) for _ in range(n)] for _ in range(m)]


def _decs(rng, m, n):
    return [[round(rng.uniform(-4, 4), 1) for _ in range(n)] for _ in range(m)]


def tests():
    rng = random.Random(77)
    F = {"tag": "Follow-up"}
    t = [
        fn("One column: just normalise it", "qr", [[3], [4]], expected=[[[0.6], [0.8]], [[5.0]]], **T),
        fn("Already upper triangular", "qr", [[1, 1], [0, 1]], expected=[[[1.0, 0.0], [0.0, 1.0]], [[1.0, 1.0], [0.0, 1.0]]], **T),
        fn("A line through three points", "qr", [[1, 0], [1, 1], [1, 2]],
           expected=[[[1 / r3, -1 / r2], [1 / r3, 0.0], [1 / r3, 1 / r2]], [[r3, r3], [0.0, r2]]], **T),
        fn("Three by three", "qr", [[1, 1, 0], [1, 0, 1], [0, 1, 1]],
           expected=[[[1 / r2, 1 / r6, -1 / r3], [1 / r2, -1 / r6, 1 / r3], [0.0, 2 / r6, 1 / r3]],
                     [[r2, 1 / r2, 1 / r2], [0.0, r6 / 2, 1 / r6], [0.0, 0.0, 2 / r3]]], **T),
        fn("The diagonal of R stays positive", "qr", [[0, -3], [-2, 1]],
           expected=[[[0.0, -1.0], [-1.0, 0.0]], [[2.0, -1.0], [0.0, 3.0]]], **T),
        fn("Second column is twice the first", "qr", [[1, 2], [2, 4], [3, 6]], expected=None),
        fn("Third column is the sum of the first two", "qr", [[1, 0, 1], [0, 1, 1], [1, 1, 2]], expected=None),
        fn("More columns than rows", "qr", [[1, 2, 3], [4, 5, 6]], expected=None),
        fn("Follow-up: two vectors in the plane", "orthonormal_basis", [[3, 4], [1, 0]], expected=[[0.6, 0.8], [0.8, -0.6]], **F, **T),
        fn("Follow-up: the same two in the other order", "orthonormal_basis", [[1, 0], [3, 4]], expected=[[1.0, 0.0], [0.0, 1.0]], **F, **T),
        fn("Follow-up: a multiple of an earlier vector is skipped", "orthonormal_basis", [[1, 1, 0], [2, 2, 0], [0, 0, 5]],
           expected=[[1 / r2, 1 / r2, 0.0], [0.0, 0.0, 1.0]], **F, **T),
        fn("Follow-up: three vectors in a plane", "orthonormal_basis", [[1, 0], [1, 1], [0, 1]], expected=[[1.0, 0.0], [0.0, 1.0]], **F, **T),
        fn("Follow-up: the zero vector is skipped", "orthonormal_basis", [[0, 0], [0, -2]], expected=[[0.0, -1.0]], **F, **T),
        fn("Follow-up: nothing but zeros", "orthonormal_basis", [[0, 0, 0], [0, 0, 0]], expected=[], **F),
    ]
    t.append(fn("Random integers, 5 x 3", "qr", _ints(rng, 5, 3), hidden=True, **T))
    t.append(fn("Random integers, 6 x 6", "qr", _ints(rng, 6, 6), hidden=True, **T))
    t.append(fn("Random decimals, 8 x 4", "qr", _decs(rng, 8, 4), hidden=True, **T))
    t.append(fn("Random decimals, 7 x 5", "qr", _decs(rng, 7, 5), hidden=True, **T))
    D = _ints(rng, 6, 3)
    for row in D:
        row.append(2 * row[0] - row[2])            # fourth column = 2 * first - third
    t.append(fn("Random 6 x 4 with a dependent last column", "qr", D, expected=None, hidden=True))
    t.append(fn("A zero column", "qr", [[2, 0, 1], [1, 0, 3], [0, 0, 1], [4, 0, 2]], expected=None, hidden=True))
    V = _ints(rng, 3, 5)
    V = [V[0], V[1], [a - 2 * b for a, b in zip(V[0], V[1])], V[2], [a + b + c for a, b, c in zip(*V)]]
    t.append(fn("Follow-up: five vectors in R^5, two of them redundant", "orthonormal_basis", V, hidden=True, **F, **T))
    t.append(fn("Follow-up: six random vectors in R^4", "orthonormal_basis", _ints(rng, 6, 4), hidden=True, **F, **T))
    t.append(fn("Follow-up: random decimals, four vectors in R^7", "orthonormal_basis", _decs(rng, 4, 7), hidden=True, **F, **T))
    W = _ints(rng, 2, 6)
    W = [W[0], [3 * a for a in W[0]], [0] * 6, W[1], [a - b for a, b in zip(W[0], W[1])]]
    t.append(fn("Follow-up: a multiple, a zero vector and a difference", "orthonormal_basis", W, hidden=True, **F, **T))
    return t
