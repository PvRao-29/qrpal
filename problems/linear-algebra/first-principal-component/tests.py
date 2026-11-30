import math
import random
from engine.spec import fn

T = {"rtol": 1e-6, "atol": 1e-9}        # eigenvalues and variance fractions
V = {"rtol": 1e-6, "atol": 1e-6}        # eigenvector entries


def _orthonormal(rng, n):
    """n random orthonormal vectors (Gram-Schmidt on Gaussian vectors, re-orthogonalised once)."""
    Q = []
    while len(Q) < n:
        v = [rng.gauss(0, 1) for _ in range(n)]
        for _ in range(2):
            for q in Q:
                d = sum(a * b for a, b in zip(v, q))
                v = [a - d * b for a, b in zip(v, q)]
        norm = math.sqrt(sum(a * a for a in v))
        if norm > 0.1:
            Q.append([a / norm for a in v])
    return Q


def _with_spectrum(rng, spectrum):
    """A = sum_k l_k q_k q_k' for random orthonormal q_k. Returns (A, q_1 with its largest entry made positive).
    Redraws until the largest entry of q_1 is clearly the largest, so the sign rule is unambiguous."""
    n = len(spectrum)
    while True:
        Q = _orthonormal(rng, n)
        mags = sorted((abs(x) for x in Q[0]), reverse=True)
        if n == 1 or mags[0] - mags[1] >= 0.05:
            break
    A = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            A[i][j] = A[j][i] = sum(l * q[i] * q[j] for l, q in zip(spectrum, Q))
    big = max(Q[0], key=abs)
    return A, [x if big > 0 else -x for x in Q[0]]


def tests():
    rng = random.Random(79)
    F = {"tag": "Follow-up"}
    equi = [[1.0 if i == j else 0.5 for j in range(4)] for i in range(4)]
    # Q diag(10, 4, 2, 1) Q with the Householder reflection Q = I - u u'/10, u = (1, 1, 3, 3); eigenvectors = columns of Q
    refl = [[8.41, -0.99, -2.37, -2.07], [-0.99, 3.61, -0.57, -0.27], [-2.37, -0.57, 2.09, 0.99], [-2.07, -0.27, 0.99, 2.89]]
    # (8 h2 h2' + 4 h1 h1' + 2 h3 h3' + h4 h4') / 4 with h1 = (1,1,1,1), h2 = (1,-1,1,-1), h3 = (1,1,-1,-1), h4 = (1,-1,-1,1)
    checker = [[3.75, -0.75, 2.25, -1.25], [-0.75, 3.75, -1.25, 2.25], [2.25, -1.25, 3.75, -0.75], [-1.25, 2.25, -0.75, 3.75]]
    t = [
        fn("Two assets, correlation 0.5, variance 2", "top_eigenvalue", [[2, 1], [1, 2]], expected=3.0, **T),
        fn("Two assets: share of variance", "explained_variance", [[2, 1], [1, 2]], expected=0.75, **T),
        fn("Diagonal: the largest variance", "top_eigenvalue", [[1, 0, 0], [0, 2, 0], [0, 0, 5]], expected=5.0, **T),
        fn("Top eigenvector orthogonal to (1, 1)", "top_eigenvalue", [[2, -1], [-1, 2]], expected=3.0, **T),
        fn("Equicorrelation 0.5 on four assets", "top_eigenvalue", equi, expected=2.5, **T),
        fn("Equicorrelation 0.5: share of variance", "explained_variance", equi, expected=0.625, **T),
        fn("Rank one: a single factor explains everything", "explained_variance", [[1, 2, 2], [2, 4, 4], [2, 4, 4]], expected=1.0, **T),
        fn("Spectrum 10, 4, 2, 1 in a rotated basis", "top_eigenvalue", refl, expected=10.0, **T),
        fn("Zero matrix", "top_eigenvalue", [[0, 0], [0, 0]], expected=0.0, **T),
        fn("Zero matrix: no variance to explain", "explained_variance", [[0, 0], [0, 0]], expected=None),
        fn("Follow-up: eigenvalues 6 and 1", "top_eigenvector", [[5, 2], [2, 2]], expected=[2 / math.sqrt(5), 1 / math.sqrt(5)], **F, **V),
        fn("Follow-up: diagonal", "top_eigenvector", [[1, 0, 0], [0, 2, 0], [0, 0, 5]], expected=[0.0, 0.0, 1.0], **F, **V),
        fn("Follow-up: sign rule, largest entry made positive", "top_eigenvector", [[5, 6, -12], [6, 10, -18], [-12, -18, 37]], expected=[-2 / 7, -3 / 7, 6 / 7], **F, **V),
        fn("Follow-up: spectrum 10, 4, 2, 1 in a rotated basis", "top_eigenvector", refl, expected=[0.9, -0.1, -0.3, -0.3], **F, **V),
    ]
    # hidden: known spectra in random orthonormal bases, so every answer is pinned by construction
    t.append(fn("Top eigenvector orthogonal to (1, 1, 1, 1)", "top_eigenvalue", checker, expected=8.0, hidden=True, **T))
    for i, spec in enumerate([[6.4, 5.5, 1.2], [9.0, 7.6, 7.0, 3.1, 0.4], [3.3, 1.1, 0.9, 0.5, 0.0, 0.0], [7.5, 6.6, 6.0, 5.2, 4.0, 2.5, 1.0, 0.3]]):
        A, _ = _with_spectrum(rng, spec)
        if i % 2 == 0:
            t.append(fn(f"Random basis, n = {len(spec)}: top eigenvalue", "top_eigenvalue", A, expected=spec[0], hidden=True, **T))
        else:
            t.append(fn(f"Random basis, n = {len(spec)}: share of variance", "explained_variance", A, expected=spec[0] / sum(spec), hidden=True, **T))
    for spec in ([5.0, 4.0, 1.0], [8.2, 6.5, 6.0, 2.0, 0.5], [4.0, 3.2, 3.0, 2.5, 1.0, 0.2, 0.0], [2.6, 0.9]):
        A, q = _with_spectrum(rng, spec)
        t.append(fn(f"Follow-up: random basis, n = {len(spec)}", "top_eigenvector", A, expected=q, hidden=True, **F, **V))
    return t
