import math
import random
from engine.spec import fn

T = {"rtol": 1e-8, "atol": 1e-9}


# ---- matrices with a known spectrum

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
    """A = sum_k l_k q_k q_k' for random orthonormal q_k: a symmetric matrix whose eigenvalues are `spectrum`."""
    n = len(spectrum)
    Q = _orthonormal(rng, n)
    A = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            A[i][j] = A[j][i] = sum(l * q[i] * q[j] for l, q in zip(spectrum, Q))
    return A


def _second_difference(n):
    return [[2 if i == j else (-1 if abs(i - j) == 1 else 0) for j in range(n)] for i in range(n)]


def _circulant(first):
    n = len(first)
    return [[first[(j - i) % n] for j in range(n)] for i in range(n)]


def _equi(n, rho):
    return [[1.0 if i == j else rho for j in range(n)] for i in range(n)]


# ---- closed-form repairs (independent of any eigen-solver)

def _repair_equi(n, rho, floor):
    """Equicorrelation: eigenvalue 1 + (n-1) rho on the ones direction, 1 - rho on everything orthogonal to it."""
    m1, m2 = max(1 + (n - 1) * rho, floor), max(1 - rho, floor)
    off = (m1 - m2) / (m1 + (n - 1) * m2)
    return _equi(n, off)


def _repair_circulant(first, floor):
    """A symmetric circulant is diagonal in the Fourier basis, so any function of it is again a circulant."""
    n = len(first)
    lam = [sum(first[j] * math.cos(2 * math.pi * j * k / n) for j in range(n)) for k in range(n)]
    m = [max(x, floor) for x in lam]
    b = [sum(m[k] * math.cos(2 * math.pi * j * k / n) for k in range(n)) / n for j in range(n)]
    return _circulant([1.0] + [b[j] / b[0] for j in range(1, n)])


def _random_symmetric_unit_diagonal(rng, n):
    C = [[1.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            C[i][j] = C[j][i] = round(rng.uniform(-0.9, 0.9), 2)
    return C


def _pairwise(rng, n, T_obs, p_missing):
    """Correlations estimated pair by pair from series with missing values: each entry uses only the dates on
    which both series were observed, so different entries come from different samples."""
    f = [rng.gauss(0, 1) for _ in range(T_obs)]
    X = [[0.6 * f[t] + 0.8 * rng.gauss(0, 1) for t in range(T_obs)] for _ in range(n)]
    seen = [[rng.random() > p_missing for _ in range(T_obs)] for _ in range(n)]
    C = [[1.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            idx = [t for t in range(T_obs) if seen[i][t] and seen[j][t]]
            r = 0.0
            if len(idx) >= 3:
                x, y = [X[i][t] for t in idx], [X[j][t] for t in idx]
                mx, my = sum(x) / len(x), sum(y) / len(y)
                sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
                sxx, syy = sum((a - mx) ** 2 for a in x), sum((b - my) ** 2 for b in y)
                r = sxy / math.sqrt(sxx * syy)
            C[i][j] = C[j][i] = round(r, 3)
    return C


def tests():
    rng = random.Random(1917)
    F = {"tag": "Follow-up"}
    bad3 = [[1, 0.9, -0.9], [0.9, 1, 0.9], [-0.9, 0.9, 1]]
    ring5 = [1, 0.9, -0.9, -0.9, 0.9]
    t = [
        fn("Two by two", "eigenvalues", [[2, 1], [1, 2]], expected=[3.0, 1.0], **T),
        fn("Equal size, opposite sign", "eigenvalues", [[0, 1], [1, 0]], expected=[1.0, -1.0], **T),
        fn("Diagonal, to be sorted", "eigenvalues", [[1, 0, 0], [0, 5, 0], [0, 0, -2]], expected=[5.0, 1.0, -2.0], **T),
        fn("Second-difference matrix", "eigenvalues", _second_difference(3), expected=[2 + math.sqrt(2), 2.0, 2 - math.sqrt(2)], **T),
        fn("A repeated eigenvalue: equicorrelation 0.5", "eigenvalues", _equi(4, 0.5), expected=[2.5, 0.5, 0.5, 0.5], **T),
        fn("Rank one: a repeated zero", "eigenvalues", [[1, 2, 2], [2, 4, 4], [2, 4, 4]], expected=[9.0, 0.0, 0.0], **T),
        fn("Repeated and negative", "eigenvalues", [[3, -2, -2, 0], [-2, 3, 0, 2], [-2, 0, 3, 2], [0, 2, 2, 3]], expected=[7.0, 3.0, 3.0, -1.0], **T),
        fn("Three impossible correlations", "eigenvalues", bad3, expected=[1.9, 1.9, -0.8], **T),
        fn("Zero matrix", "eigenvalues", [[0, 0], [0, 0]], expected=[0.0, 0.0], **T),
        fn("One by one", "eigenvalues", [[-3]], expected=[-3.0], **T),
        fn("Follow-up: a valid matrix is left alone", "repair_correlation", [[1, 0.3, 0.2], [0.3, 1, 0.1], [0.2, 0.1, 1]], 0.01,
           expected=[[1, 0.3, 0.2], [0.3, 1, 0.1], [0.2, 0.1, 1]], **F, **T),
        fn("Follow-up: three impossible correlations, floor 0", "repair_correlation", bad3, 0,
           expected=[[1, 0.5, -0.5], [0.5, 1, 0.5], [-0.5, 0.5, 1]], **F, **T),
        # pinned from an independent solver (shifted QR algorithm), to 12 digits
        fn("Follow-up: an override that breaks the matrix", "repair_correlation", [[1, 0.9, 0.3], [0.9, 1, -0.4], [0.3, -0.4, 1]], 0,
           expected=[[1.0, 0.809745946251, 0.260409104681], [0.809745946251, 1.0, -0.355670519343], [0.260409104681, -0.355670519343, 1.0]], **F, **T),
        fn("Follow-up: all three pairs at -0.8, floor 0", "repair_correlation", _equi(3, -0.8), 0, expected=_equi(3, -0.5), **F, **T),
        fn("Follow-up: the same with floor 0.1", "repair_correlation", _equi(3, -0.8), 0.1, expected=_repair_equi(3, -0.8, 0.1), **F, **T),
        fn("Follow-up: a floor that lifts three equal eigenvalues", "repair_correlation", _equi(4, 0.9), 0.3, expected=_repair_equi(4, 0.9, 0.3), **F, **T),
        fn("Follow-up: a ring of five, two equal negative eigenvalues", "repair_correlation", _circulant(ring5), 0.05,
           expected=_repair_circulant(ring5, 0.05), **F, **T),
    ]
    # hidden, part 1: spectra pinned by construction or by a closed form
    k = 8
    t.append(fn("Second-difference matrix, n = 8", "eigenvalues", _second_difference(k),
                expected=sorted((2 - 2 * math.cos(j * math.pi / (k + 1)) for j in range(1, k + 1)), reverse=True), hidden=True, **T))
    for name, spec in [
        ("Symmetric pairs of eigenvalues", [3.0, 1.0, -1.0, -3.0]),
        ("Two eigenvalues that agree to seven digits", [2.0, 1.9999999, 1.0, 0.5, -1.9999995]),
        ("Repeated and zero eigenvalues, n = 7", [4.0, 4.0, 4.0, 1.5, 0.0, 0.0, -2.0]),
        ("Random basis, n = 10", [9.5, 7.25, 7.25, 3.0, 1.0, 1.0, 1.0, 0.0, -0.5, -6.0]),
    ]:
        t.append(fn(name, "eigenvalues", _with_spectrum(rng, spec), expected=spec, hidden=True, **T))
    R = [[0] * 6 for _ in range(6)]
    for i in range(6):
        for j in range(i, 6):
            R[i][j] = R[j][i] = rng.randint(-9, 9)
    t.append(fn("Random integers, n = 6", "eigenvalues", R, hidden=True, **T))
    # hidden, follow-up
    ring7 = [1, 0.8, -0.6, 0.1, 0.1, -0.6, 0.8]
    t.append(fn("Follow-up: a ring of seven", "repair_correlation", _circulant(ring7), 0.0, expected=_repair_circulant(ring7, 0.0), hidden=True, **F, **T))
    t.append(fn("Follow-up: six assets all at -0.5", "repair_correlation", _equi(6, -0.5), 0.02, expected=_repair_equi(6, -0.5, 0.02), hidden=True, **F, **T))
    for n, floor in ((4, 0.0), (6, 0.01), (8, 0.05), (10, 0.1)):
        t.append(fn(f"Follow-up: random entries, n = {n}, floor {floor}", "repair_correlation", _random_symmetric_unit_diagonal(rng, n), floor, hidden=True, **F, **T))
    t.append(fn("Follow-up: pairwise estimates with missing data, n = 8", "repair_correlation", _pairwise(rng, 8, 12, 0.4), 0.02, hidden=True, **F, **T))
    return t
