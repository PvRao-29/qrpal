import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}


def _gram(B):
    """B B' for a list-of-rows B: always symmetric positive semidefinite, with rank = rank(B)."""
    return [[sum(x * y for x, y in zip(r, s)) for s in B] for r in B]


def _lower(rng, n):
    """Random integer lower-triangular L with a positive diagonal."""
    return [[(rng.randint(1, 4) if i == j else rng.randint(-3, 3)) if j <= i else 0 for j in range(n)] for i in range(n)]


def tests():
    rng = random.Random(67)
    F1 = {"tag": "Follow-up"}
    F2 = {"tag": "Follow-up 2"}
    s = math.sqrt(0.19 * 0.36)
    # B B' for B = [[1.1, 0.2], [0.3, 1.4], [1.5, 0.6]], written out as exact decimals: rank 2, so the third pivot is
    # zero in exact arithmetic and a rounding error of either sign in floating point
    two_obs = [[1.25, 0.61, 1.77], [0.61, 2.05, 1.29], [1.77, 1.29, 2.61]]
    t = [
        fn("Two by two", "cholesky", [[4, 2], [2, 5]], expected=[[2, 0], [1, 2]], **T),
        fn("Three by three", "cholesky", [[4, 12, -16], [12, 37, -43], [-16, -43, 98]], expected=[[2, 0, 0], [6, 1, 0], [-8, 5, 3]], **T),
        fn("A correlation of 0.6", "cholesky", [[1, 0.6], [0.6, 1]], expected=[[1, 0], [0.6, 0.8]], **T),
        fn("Singular: perfectly correlated pair", "cholesky", [[1, 1], [1, 1]], expected=None),
        fn("Indefinite", "cholesky", [[1, 2], [2, 1]], expected=None),
        fn("Not symmetric", "cholesky", [[2, 1], [0, 2]], expected=None),
        fn("Three assets, two observations: singular up to rounding", "cholesky", two_obs, expected=None),
        fn("Follow-up: singular but fine", "is_positive_semidefinite", [[1, 1], [1, 1]], expected=True, **F1),
        fn("Follow-up: the zero matrix", "is_positive_semidefinite", [[0, 0, 0], [0, 0, 0], [0, 0, 0]], expected=True, **F1),
        fn("Follow-up: leading minors 1, 0, 0 are not enough", "is_positive_semidefinite", [[1, 1, 1], [1, 1, 1], [1, 1, 0]], expected=False, **F1),
        fn("Follow-up: three assets, two observations", "is_positive_semidefinite", two_obs, expected=True, **F1),
        fn("Follow-up: correlations 0.9, 0.8 and 0.3", "is_positive_semidefinite", [[1, 0.9, 0.3], [0.9, 1, 0.8], [0.3, 0.8, 1]], expected=False, **F1),
        fn("Follow-up 2: the classic 0.9 and 0.8", "third_corr_range", 0.9, 0.8, expected=[0.72 - s, 0.72 + s], **F2, **T),
        fn("Follow-up 2: a 3-4-5 pair", "third_corr_range", 0.6, 0.8, expected=[0.0, 0.96], **F2, **T),
        fn("Follow-up 2: Y tells you nothing", "third_corr_range", 0, 0, expected=[-1.0, 1.0], **F2, **T),
        fn("Follow-up 2: X is Y", "third_corr_range", 1, 0.3, expected=[0.3, 0.3], **F2, **T),
    ]
    # hidden Cholesky: A = L L' with an integer L, so the factor is known exactly
    L = _lower(rng, 5)
    t.append(fn("Random L L', n = 5", "cholesky", _gram(L), expected=L, hidden=True, **T))
    B = [[rng.randint(-3, 3) for _ in range(2)] for _ in range(4)]
    t.append(fn("Random rank-2 Gram matrix, n = 4", "cholesky", _gram(B), expected=None, hidden=True))
    A = _gram(_lower(rng, 4))
    A[1][3] += 1
    t.append(fn("Random L L' with one entry nudged", "cholesky", A, expected=None, hidden=True))
    # hidden PSD checks
    B = [[rng.randint(-3, 3) for _ in range(3)] for _ in range(6)]
    t.append(fn("Follow-up: random rank-3 Gram matrix, n = 6", "is_positive_semidefinite", _gram(B), expected=True, hidden=True, **F1))
    A = _gram(B)
    A[4][4] -= 1          # one variance shaved: checked offline (exact minors), smallest eigenvalue is about -0.53
    t.append(fn("Follow-up: the same with one variance shaved", "is_positive_semidefinite", A, expected=False, hidden=True, **F1))
    t.append(fn("Follow-up: leading minors 4, 0, 0", "is_positive_semidefinite", [[4, 2, 6], [2, 1, 3], [6, 3, 5]], expected=False, hidden=True, **F1))
    for i in range(2):
        t.append(fn(f"Follow-up 2: random a and b #{i + 1}", "third_corr_range", round(rng.uniform(-0.99, 0.99), 3), round(rng.uniform(-0.99, 0.99), 3), hidden=True, **F2, **T))
    t.append(fn("Follow-up 2: both negative", "third_corr_range", -0.9, -0.8, expected=[0.72 - s, 0.72 + s], hidden=True, **F2, **T))
    return t
