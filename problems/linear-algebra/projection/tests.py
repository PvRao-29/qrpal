import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}
Z = {"rtol": 1e-9, "atol": 1e-6}       # for residual norms that are exactly zero


def _design(rng, m, n, intercept=True):
    """Random m x n integer design matrix (first column all ones when intercept=True), redrawn until its
    columns are comfortably independent."""
    while True:
        A = [[1 if (j == 0 and intercept) else rng.randint(-4, 4) for j in range(n)] for i in range(m)]
        if _well_conditioned(A):
            return A


def _well_conditioned(A):
    """Reject nearly dependent columns: every Cholesky pivot of A'A must be comfortably positive."""
    m, n = len(A), len(A[0])
    G = [[sum(A[k][i] * A[k][j] for k in range(m)) for j in range(n)] for i in range(n)]
    L = [[0.0] * n for _ in range(n)]
    for j in range(n):
        d = G[j][j] - sum(L[j][k] ** 2 for k in range(j))
        if d < 0.5:
            return False
        L[j][j] = math.sqrt(d)
        for i in range(j + 1, n):
            L[i][j] = (G[i][j] - sum(L[i][k] * L[j][k] for k in range(j))) / L[j][j]
    return True


def tests():
    rng = random.Random(53)
    F = {"tag": "Follow-up"}
    line = [[1, 0], [1, 1], [1, 2]]
    t = [
        fn("Onto a single vector", "project", [[1], [2], [2]], [3, 0, 3], expected=[1.0, 2.0, 2.0], **T),
        fn("Onto a single vector: what is left over", "residual_norm", [[1], [2], [2]], [3, 0, 3], expected=3.0, **T),
        fn("Onto the constant vector: the mean", "project", [[1], [1], [1], [1]], [1, 2, 3, 6], expected=[3.0, 3.0, 3.0, 3.0], **T),
        fn("Fitting a line through three points", "project", line, [1, 0, 2], expected=[0.5, 1.0, 1.5], **T),
        fn("Fitting a line: residual", "residual_norm", line, [1, 0, 2], expected=math.sqrt(1.5), **T),
        fn("Projecting those fitted values again changes nothing", "project", line, [0.5, 1, 1.5], expected=[0.5, 1.0, 1.5], **T),
        fn("y already in the column space: nothing left", "residual_norm", line, [1, 3, 5], expected=0.0, **Z),
        fn("y orthogonal to every column", "project", [[1, 0], [0, 1], [0, 0]], [0, 0, 5], expected=[0.0, 0.0, 0.0], **T),
        fn("Square invertible A reproduces y", "project", [[2, 1], [1, 3]], [4, -7], expected=[4.0, -7.0], **T),
        fn("Follow-up: intercept only", "leverage", [[1], [1], [1], [1]], expected=[0.25, 0.25, 0.25, 0.25], **F, **T),
        fn("Follow-up: a line through x = -1, 0, 1", "leverage", [[1, -1], [1, 0], [1, 1]], expected=[5 / 6, 1 / 3, 5 / 6], **F, **T),
        fn("Follow-up: a dummy for the last row", "leverage", [[1, 0], [1, 0], [1, 0], [1, 1]], expected=[1 / 3, 1 / 3, 1 / 3, 1.0], **F, **T),
        fn("Follow-up: single column", "leverage", [[1], [2], [2]], expected=[1 / 9, 4 / 9, 4 / 9], **F, **T),
    ]
    for m, n in [(6, 2), (8, 4)]:
        A = _design(rng, m, n)
        y = [rng.randint(-9, 9) for _ in range(m)]
        t.append(fn(f"Random {m}x{n} design: projection", "project", A, y, hidden=True, **T))
        t.append(fn(f"Random {m}x{n} design: residual", "residual_norm", A, y, hidden=True, **T))
    A = _design(rng, 5, 1, intercept=False)
    t.append(fn("Random single column, no intercept", "project", A, [round(rng.uniform(-3, 3), 1) for _ in range(5)], hidden=True, **T))
    for m, n in [(6, 2), (8, 3)]:
        t.append(fn(f"Follow-up: random {m}x{n} design", "leverage", _design(rng, m, n), hidden=True, **F, **T))
    t.append(fn("Follow-up: random square design", "leverage", _design(rng, 5, 5), expected=[1.0] * 5, hidden=True, **F, **T))
    return t
