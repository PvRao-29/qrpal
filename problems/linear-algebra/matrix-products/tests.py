import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}


def _ints(rng, m, n, lo=-9, hi=9):
    return [[rng.randint(lo, hi) for _ in range(n)] for _ in range(m)]


def _decs(rng, m, n):
    return [[round(rng.uniform(-3, 3), 2) for _ in range(n)] for _ in range(m)]


def tests():
    rng = random.Random(404)
    F = {"tag": "Follow-up"}
    A, B = [[1, 2], [3, 4]], [[5, 6], [7, 8]]
    t = [
        fn("Two by two", "matmul", A, B, expected=[[19, 22], [43, 50]], **T),
        fn("The other order gives a different matrix", "matmul", B, A, expected=[[23, 34], [31, 46]], **T),
        fn("Row times column: a dot product", "matmul", [[1, 2]], [[3], [4]], expected=[[11]], **T),
        fn("Column times row: an outer product", "matmul", [[1], [2]], [[3, 4]], expected=[[3, 4], [6, 8]], **T),
        fn("2 x 3 times 3 x 2", "matmul", [[1, 0, 2], [0, 1, -1]], [[1, 2], [3, 4], [5, 6]], expected=[[11, 14], [-2, -2]], **T),
        fn("Shapes do not fit", "matmul", A, [[1, 2, 3]], expected=None),
        fn("Transpose of a 2 x 3", "transpose", [[1, 2, 3], [4, 5, 6]], expected=[[1, 4], [2, 5], [3, 6]], **T),
        fn("Transpose of a row is a column", "transpose", [[7, 8, 9]], expected=[[7], [8], [9]], **T),
        fn("Trace", "trace", [[19, 22], [43, 50]], expected=69, **T),
        fn("Trace of a 3 x 3", "trace", [[1, 9, 9], [9, -2.5, 9], [9, 9, 4]], expected=2.5, **T),
        fn("Follow-up: tr(AB)", "trace_of_product", A, B, expected=69, **F, **T),
        fn("Follow-up: tr(BA) is the same number", "trace_of_product", B, A, expected=69, **F, **T),
        fn("Follow-up: AB is 2 x 2 here, BA would be 3 x 3", "trace_of_product", [[1, 0, 2], [0, 1, -1]], [[1, 2], [3, 4], [5, 6]], expected=9, **F, **T),
        fn("Follow-up: tr(u v') is the dot product", "trace_of_product", [[1], [2], [3]], [[4, 5, 6]], expected=32, **F, **T),
        fn("Follow-up: a symmetric quadratic form", "quadratic_form", [[2, 1], [1, 3]], [1, -1], expected=3, **F, **T),
        fn("Follow-up: A need not be symmetric", "quadratic_form", [[1, 2], [0, 3]], [1, 1], expected=6, **F, **T),
        fn("Follow-up: the identity gives the squared length", "quadratic_form", [[1, 0, 0], [0, 1, 0], [0, 0, 1]], [1, 2, 2], expected=9, **F, **T),
    ]
    t.append(fn("Random 3 x 5 times 5 x 4", "matmul", _ints(rng, 3, 5), _ints(rng, 5, 4), hidden=True, **T))
    t.append(fn("Random decimals, 6 x 6", "matmul", _decs(rng, 6, 6), _decs(rng, 6, 6), hidden=True, **T))
    t.append(fn("Random 4 x 7 against 4 x 7: shapes do not fit", "matmul", _ints(rng, 4, 7), _ints(rng, 4, 7), expected=None, hidden=True))
    t.append(fn("Random transpose, 5 x 3", "transpose", _decs(rng, 5, 3), hidden=True, **T))
    t.append(fn("Random trace, n = 9", "trace", _decs(rng, 9, 9), hidden=True, **T))
    t.append(fn("Follow-up: random square, n = 8", "trace_of_product", _ints(rng, 8, 8), _ints(rng, 8, 8), hidden=True, **F, **T))
    t.append(fn("Follow-up: random 4 x 9 and 9 x 4", "trace_of_product", _decs(rng, 4, 9), _decs(rng, 9, 4), hidden=True, **F, **T))
    t.append(fn("Follow-up: random square, n = 60", "trace_of_product", _ints(rng, 60, 60), _ints(rng, 60, 60), hidden=True, **F, **T))
    t.append(fn("Follow-up: random quadratic form, n = 7", "quadratic_form", _decs(rng, 7, 7), [round(rng.uniform(-2, 2), 2) for _ in range(7)], hidden=True, **F, **T))
    t.append(fn("Follow-up: a skew-symmetric A gives 0", "quadratic_form", [[0, 2, -1, 4], [-2, 0, 3, 5], [1, -3, 0, -6], [-4, -5, 6, 0]], [3, -1, 2, 5], expected=0, hidden=True, **F, **T))
    return t


def scale(n):
    rng = random.Random(n)
    return fn(f"n={n}", "trace_of_product", _ints(rng, n, n), _ints(rng, n, n))


SCALE = {"sizes": [30, 45, 70, 100, 150, 220, 320, 480], "label": "n (A and B are n x n)", "per_op": False}
