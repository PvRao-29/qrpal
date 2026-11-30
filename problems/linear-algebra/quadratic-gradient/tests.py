import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}


def _square(rng, n, lo=-4, hi=4):
    return [[rng.randint(lo, hi) for _ in range(n)] for _ in range(n)]


def _pd_plus_skew(rng, n):
    """A = B B' + I + K with K skew-symmetric: the symmetric part B B' + I has every eigenvalue >= 1."""
    B = _square(rng, n, -2, 2)
    A = [[sum(B[i][k] * B[j][k] for k in range(n)) + (1 if i == j else 0) for j in range(n)] for i in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            k = rng.randint(-5, 5)
            A[i][j] += k
            A[j][i] -= k
    return A


def tests():
    rng = random.Random(23)
    F = {"tag": "Follow-up"}
    t = [
        fn("Worked example: gradient", "gradient", [[1, 2], [0, 3]], [1, -1], [1, 1], expected=[5, 7], **T),
        fn("Worked example: Hessian", "hessian", [[1, 2], [0, 3]], expected=[[2, 2], [2, 6]], **T),
        fn("Symmetric A: the 2Ax shortcut is fine", "gradient", [[2, 1], [1, 2]], [0, 0], [1, -1], expected=[2, -2], **T),
        fn("Skew-symmetric A contributes nothing", "gradient", [[0, 1], [-1, 0]], [3, 4], [5, 6], expected=[3, 4], **T),
        fn("One variable: 3x^2 + 2x at x = -1", "gradient", [[3]], [2], [-1], expected=[-4], **T),
        fn("At the origin the gradient is b", "gradient", [[1, 5, 2], [0, 2, 1], [3, 0, 4]], [0.5, -1.5, 2], [0, 0, 0], expected=[0.5, -1.5, 2], **T),
        fn("Follow-up: worked example", "minimiser", [[1, 2], [0, 3]], [1, -1], expected=[-1, 0.5], **F, **T),
        fn("Follow-up: one variable", "minimiser", [[3]], [6], expected=[-1], **F, **T),
        fn("Follow-up: lopsided A, definite symmetric part", "minimiser", [[1, 3], [-1, 2]], [2, 2], expected=[-1, 0], **F, **T),
        fn("Follow-up: A has eigenvalues 1 and 1, but a saddle", "minimiser", [[1, 4], [0, 1]], [1, 1], expected=None, **F),
        fn("Follow-up: flat direction, minimum not unique", "minimiser", [[1, 1], [1, 1]], [0, 0], expected=None, **F),
        fn("Follow-up: a maximum, not a minimum", "minimiser", [[-2, 0], [0, -1]], [1, 1], expected=None, **F),
    ]
    for n in [3, 6]:
        A = _square(rng, n)
        b = [rng.randint(-5, 5) for _ in range(n)]
        x = [round(rng.uniform(-2, 2), 2) for _ in range(n)]
        t.append(fn(f"Random gradient, n = {n}", "gradient", A, b, x, hidden=True, **T))
    t.append(fn("Random Hessian, n = 4", "hessian", _square(rng, 4), hidden=True, **T))
    for n in [2, 4, 6]:
        A = _pd_plus_skew(rng, n)
        b = [rng.randint(-6, 6) for _ in range(n)]
        t.append(fn(f"Follow-up: random bowl, n = {n}", "minimiser", A, b, hidden=True, **F, **T))
    A = _pd_plus_skew(rng, 4)
    A[2][2] = -1                      # e_3' A e_3 < 0: the symmetric part cannot be positive definite
    t.append(fn("Follow-up: random matrix with a downhill axis", "minimiser", A, [1, 2, 3, 4], expected=None, hidden=True, **F))
    S = [[2, 1, 1], [1, 2, -1], [1, -1, 2]]          # singular PSD: S (1, -1, -1)' = 0
    K = [[0, 3, -2], [-3, 0, 1], [2, -1, 0]]
    t.append(fn("Follow-up: singular symmetric part hidden by a skew part", "minimiser",
                [[S[i][j] + K[i][j] for j in range(3)] for i in range(3)], [1, 0, 1], expected=None, hidden=True, **F))
    return t
