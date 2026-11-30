import math
import random
from fractions import Fraction
from engine.spec import fn

T = {"rtol": 1e-6, "atol": 1e-9}


# ---- exact answers, by a route that shares nothing with the reference solution:
#      a full-rank factorisation X = C F from exact row reduction, then b = F'(F F')^-1 (C'C)^-1 C'y.

def _fr(x):
    return Fraction(str(x))


def _solve(A, b):
    """Exact solution of a square non-singular system (Gauss-Jordan on Fractions)."""
    n = len(A)
    M = [list(A[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        p = next(i for i in range(c, n) if M[i][c] != 0)
        M[c], M[p] = M[p], M[c]
        M[c] = [v / M[c][c] for v in M[c]]
        for i in range(n):
            if i != c and M[i][c] != 0:
                f = M[i][c]
                M[i] = [u - f * v for u, v in zip(M[i], M[c])]
    return [M[i][n] for i in range(n)]


def _exact_min_norm(X, y):
    X = [[_fr(v) for v in row] for row in X]
    y = [_fr(v) for v in y]
    m, n = len(X), len(X[0])
    R = [row[:] for row in X]
    piv, r = [], 0
    for c in range(n):                                     # reduced row echelon form
        p = next((i for i in range(r, m) if R[i][c] != 0), None)
        if p is None:
            continue
        R[r], R[p] = R[p], R[r]
        R[r] = [v / R[r][c] for v in R[r]]
        for i in range(m):
            if i != r and R[i][c] != 0:
                f = R[i][c]
                R[i] = [u - f * v for u, v in zip(R[i], R[r])]
        piv.append(c)
        r += 1
        if r == m:
            break
    if r == 0:
        return [Fraction(0)] * n
    Fm = R[:r]                                             # r x n, full row rank
    C = [[X[i][c] for c in piv] for i in range(m)]         # m x r, full column rank;  X = C Fm
    CtC = [[sum(C[k][i] * C[k][j] for k in range(m)) for j in range(r)] for i in range(r)]
    Cty = [sum(C[k][i] * y[k] for k in range(m)) for i in range(r)]
    u = _solve(CtC, Cty)
    FFt = [[sum(Fm[i][k] * Fm[j][k] for k in range(n)) for j in range(r)] for i in range(r)]
    v = _solve(FFt, u)
    return [sum(Fm[i][k] * v[i] for i in range(r)) for k in range(n)]


def _exact_ridge(X, y, lam):
    X = [[_fr(v) for v in row] for row in X]
    y = [_fr(v) for v in y]
    m, n = len(X), len(X[0])
    G = [[sum(X[k][i] * X[k][j] for k in range(m)) + (_fr(lam) if i == j else 0) for j in range(n)] for i in range(n)]
    g = [sum(X[k][i] * y[k] for k in range(m)) for i in range(n)]
    return _solve(G, g)


def _mn(name, X, y, **kw):
    return fn(name, "min_norm_lstsq", X, y, expected=[float(v) for v in _exact_min_norm(X, y)], **kw, **T)


def _gap(name, X, y, lam, **kw):
    b, r = _exact_min_norm(X, y), _exact_ridge(X, y, lam)
    squared = sum((u - v) ** 2 for u, v in zip(b, r))              # an exact rational; the only rounding is the root
    return fn(name, "ridge_limit_gap", X, y, lam, expected=math.sqrt(float(squared)), **kw, **T)


# ---- test matrices

def _ints(rng, m, n, lo=-4, hi=4):
    return [[rng.randint(lo, hi) for _ in range(n)] for _ in range(m)]


def _vec(rng, m):
    return [round(rng.uniform(-5, 5), 1) for _ in range(m)]


def tests():
    rng = random.Random(3141)
    F = {"tag": "Follow-up"}
    dup = [[1, 1], [2, 2], [3, 3]]
    trap = [[1, 0, 1], [0, 1, 1], [1, 0, 1], [0, 1, 1]]            # two group dummies and an intercept
    t = [
        fn("Independent columns: ordinary least squares", "min_norm_lstsq", [[1, 0], [1, 1], [1, 2]], [1, 0, 2], expected=[0.5, 0.5], **T),
        fn("The same feature twice", "min_norm_lstsq", dup, [2, 4, 6], expected=[1.0, 1.0], **T),
        fn("The same feature twice, noisy target", "min_norm_lstsq", dup, [1, 2, 2], expected=[11 / 28, 11 / 28], **T),
        fn("One observation, two features", "min_norm_lstsq", [[3, 4]], [5], expected=[0.6, 0.8], **T),
        fn("Two observations, three features", "min_norm_lstsq", [[1, 0, 1], [0, 1, 1]], [1, 2], expected=[0.0, 1.0, 1.0], **T),
        fn("Three copies of one feature, two observations", "min_norm_lstsq", [[1, 1, 1], [2, 2, 2]], [3, 6], expected=[1.0, 1.0, 1.0], **T),
        fn("The dummy-variable trap", "min_norm_lstsq", trap, [1, 3, 3, 5], expected=[0.0, 2.0, 2.0], **T),
        fn("Dependent columns and no exact fit", "min_norm_lstsq", [[1, 1], [1, 1]], [1, 3], expected=[1.0, 1.0], **T),
        fn("A column of zeros", "min_norm_lstsq", [[1, 0], [2, 0]], [1, 2], expected=[1.0, 0.0], **T),
        fn("Nothing to fit with", "min_norm_lstsq", [[0, 0], [0, 0]], [1, 2], expected=[0.0, 0.0], **T),
        fn("Follow-up: one observation, penalty 1", "ridge_limit_gap", [[1, 1]], [2], 1, expected=math.sqrt(2) / 3, **F, **T),
        fn("Follow-up: the same, penalty 0.1", "ridge_limit_gap", [[1, 1]], [2], 0.1, expected=math.sqrt(2) * 0.1 / 2.1, **F, **T),
        fn("Follow-up: the same, penalty 0.01", "ridge_limit_gap", [[1, 1]], [2], 0.01, expected=math.sqrt(2) * 0.01 / 2.01, **F, **T),
        fn("Follow-up: orthonormal features shrink by 1 / (1 + penalty)", "ridge_limit_gap", [[1, 0], [0, 1]], [3, 4], 0.25, expected=1.0, **F, **T),
        _gap("Follow-up: the dummy-variable trap, penalty 0.05", trap, [1, 3, 3, 5], 0.05, **F),
        fn("Follow-up: nothing to fit with", "ridge_limit_gap", [[0, 0], [0, 0]], [1, 2], 0.5, expected=0.0, **F, **T),
    ]
    # hidden: exact dependencies, exact answers
    A = _ints(rng, 6, 3)
    A = [row + [row[0] + row[1]] for row in A]                      # fourth column = first + second
    yA = _vec(rng, 6)
    B = _ints(rng, 5, 7)                                            # more features than observations
    yB = _vec(rng, 5)
    C = _ints(rng, 3, 4)
    C = [[r[0], r[1], r[0], r[2], r[3], r[1]] for r in C]           # two duplicated columns ...
    C.append(C[0][:])                                               # ... and a repeated observation
    yC = _vec(rng, 4)
    D = _ints(rng, 8, 5)                                            # full column rank
    yD = _vec(rng, 8)
    u, v = [2, -1, 3, 1, -2], [1, 2, -1, 3]
    E = [[a * b for b in v] for a in u]                             # rank one
    yE = _vec(rng, 5)
    G = [[round(rng.uniform(-3, 3), 1) for _ in range(4)] for _ in range(6)]
    G = [r + [round(r[0] - r[2], 1), round(2 * r[1] + r[3], 1)] for r in G]      # two exact dependencies, decimals
    yG = _vec(rng, 6)
    t += [
        _mn("A column that is the sum of two others, 6 x 4", A, yA, hidden=True),
        _mn("More features than observations, 5 x 7", B, yB, hidden=True),
        _mn("Duplicated columns and a repeated row, 4 x 6", C, yC, hidden=True),
        _mn("Independent columns, 8 x 5", D, yD, hidden=True),
        _mn("Rank one, 5 x 4", E, yE, hidden=True),
        _mn("Two dependencies with decimals, 6 x 6", G, yG, hidden=True),
        _gap("Follow-up: 6 x 4 with a dependent column, penalty 2", A, yA, 2.0, hidden=True, **F),
        _gap("Follow-up: 5 x 7, penalty 0.3", B, yB, 0.3, hidden=True, **F),
        _gap("Follow-up: duplicated columns, penalty 0.05", C, yC, 0.05, hidden=True, **F),
        _gap("Follow-up: rank one, penalty 0.004", E, yE, 0.004, hidden=True, **F),
        _gap("Follow-up: independent columns, penalty 0.5", D, yD, 0.5, hidden=True, **F),
    ]
    return t
