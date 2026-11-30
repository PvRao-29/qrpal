import math
import random
from fractions import Fraction
from engine.spec import fn

T = {"rtol": 1e-6, "atol": 1e-12}
F = {"tag": "Follow-up", **T}


def _exact(X, y=None):
    """Reference values in exact rational arithmetic, on the exact binary values of the inputs.

    Returns the least-squares coefficients if y is given, else the Frobenius condition number
    sqrt(sum of squared entries * trace((X'X)^-1)). No floating-point method is trusted for the expected values:
    the only rounding is the final conversion to float.
    """
    A = [[Fraction(v) for v in row] for row in X]
    p = len(A[0])
    M = [[sum(r[a] * r[b] for r in A) for b in range(p)] + [Fraction(int(a == b)) for b in range(p)] for a in range(p)]
    for c in range(p):                                   # Gauss-Jordan on [X'X | I]; exact, so any non-zero pivot will do
        piv = next(r for r in range(c, p) if M[r][c] != 0)
        M[c], M[piv] = M[piv], M[c]
        d = M[c][c]
        M[c] = [v / d for v in M[c]]
        for r in range(p):
            if r != c and M[r][c] != 0:
                f = M[r][c]
                M[r] = [u - f * v for u, v in zip(M[r], M[c])]
    inv = [row[p:] for row in M]
    if y is None:
        return math.sqrt(sum(v * v for r in A for v in r) * sum(inv[a][a] for a in range(p)))
    m = [sum(r[a] * Fraction(v) for r, v in zip(A, y)) for a in range(p)]
    return [float(sum(inv[a][b] * m[b] for b in range(p))) for a in range(p)]


def _near_collinear(rng, n, p, delta, noise, combo=False):
    """Column 1 (or column 2 if combo) repeats earlier columns up to a wiggle of size delta."""
    X = []
    for _ in range(n):
        z = [round(rng.uniform(-2, 2), 2) for _ in range(p)]
        if combo:
            z[2] = round(z[0] + z[1] + delta * rng.randint(-9, 9), 9)
        else:
            z[1] = round(z[0] + delta * rng.randint(-9, 9), 9)
        X.append(z)
    b0 = [rng.choice([-1, 1]) * rng.randint(2, 5) for _ in range(p)]
    y = [round(sum(u * v for u, v in zip(r, b0)) + noise * rng.gauss(0, 1), 9) for r in X]
    return X, y


def _polynomial(rng, lo, step, n, degree, noise):
    """Powers 0..degree of n equally spaced points starting at lo: every column is close to a constant."""
    ts = [round(lo + step * i, 6) for i in range(n)]
    X = [[round(t ** j, 10) for j in range(degree + 1)] for t in ts]
    b0 = [rng.choice([-1, 1]) * rng.randint(2, 5) for _ in range(degree + 1)]
    y = [round(sum(u * v for u, v in zip(r, b0)) + noise * rng.gauss(0, 1), 9) for r in X]
    return X, y


def _plain(rng, n, p, noise):
    X = [[round(rng.gauss(0, 1), 3) for _ in range(p)] for _ in range(n)]
    b0 = [rng.uniform(-2, 2) for _ in range(p)]
    y = [round(sum(u * v for u, v in zip(r, b0)) + noise * rng.gauss(0, 1), 3) for r in X]
    return X, y


LINE_X = [[1, 0], [1, 1], [1, 2]]
# an intercept next to a regressor that only moves in the seventh decimal: y = 3 + 2 x
LEVEL_X = [[1.0, 1.0], [1.0, 1.0000001], [1.0, 1.0000003], [1.0, 1.0000006]]
LEVEL_Y = [5.0, 5.0000002, 5.0000006, 5.0000012]
# two signals that agree to seven digits: y = 2 x1 + 3 x2
PAIR_X = [[0.5, 0.5000001], [1.5, 1.4999998], [-1.0, -0.9999997], [2.0, 2.0], [-0.5, -0.5000001], [1.0, 1.0000002]]
PAIR_Y = [2.5000003, 7.4999994, -4.9999991, 10.0, -2.5000003, 5.0000006]
# a cubic trend fitted on the raw calendar year: columns 1, t, t^2, t^3 for t = 1982, 1984, ..., 2020
YEARS = list(range(1982, 2021, 2))
YEAR_X = [[1, t, t ** 2, t ** 3] for t in YEARS]
YEAR_Y = [3 - 2 * (t - 2001) + (t - 2001) ** 2 + 2 * (t - 2001) ** 3 + (0.5, -0.25, 0.125, -0.5, 0.25)[i % 5] for i, t in enumerate(YEARS)]


def tests():
    rng = random.Random(66)
    t = [
        fn("Line through three points", "lstsq", LINE_X, [1, 2, 4], expected=[5 / 6, 1.5], **T),
        fn("One column", "lstsq", [[1], [2], [2]], [3, 0, 3], expected=[1.0], **T),
        fn("Square system", "lstsq", [[2, 1], [1, 3]], [5, 10], expected=[1.0, 3.0], **T),
        fn("Orthogonal columns", "lstsq", [[1, 1], [1, -1], [1, 1], [1, -1]], [3, 1, 5, -1], expected=[2.0, 2.0], **T),
        fn("An intercept and a regressor that hardly moves", "lstsq", LEVEL_X, LEVEL_Y, expected=_exact(LEVEL_X, LEVEL_Y), **T),
        fn("Two signals that agree to seven digits", "lstsq", PAIR_X, PAIR_Y, expected=_exact(PAIR_X, PAIR_Y), **T),
        fn("Cubic trend on the raw calendar year", "lstsq", YEAR_X, YEAR_Y, expected=_exact(YEAR_X, YEAR_Y), **T),
    ]
    hidden = [
        ("Near-duplicate column #1 (n=20, p=3)", _near_collinear(rng, 20, 3, 1e-7, 0.0)),
        ("Near-duplicate column #2 (n=40, p=4)", _near_collinear(rng, 40, 4, 1e-7, 1e-6)),
        ("Near-duplicate column #3 (n=30, p=5)", _near_collinear(rng, 30, 5, 2e-7, 1e-4)),
        ("One column is nearly the sum of two others (n=40, p=4)", _near_collinear(rng, 40, 4, 1e-7, 1e-6, combo=True)),
        ("Quartic on a narrow interval (n=11, p=5)", _polynomial(rng, 1.0, 0.01, 11, 4, 1e-6)),
        ("Near-duplicate column, long sample (n=200, p=4)", _near_collinear(rng, 200, 4, 1e-7, 1e-5)),
        ("Well-conditioned noisy design (n=30, p=4)", _plain(rng, 30, 4, 1.0)),
    ]
    for name, (X, y) in hidden:
        t.append(fn(name, "lstsq", X, y, expected=_exact(X, y), hidden=True, **T))

    t += [
        fn("Follow-up: orthonormal columns", "condition_estimate", [[1, 0], [0, 1], [0, 0]], expected=2.0, **F),
        fn("Follow-up: one column", "condition_estimate", [[1], [2], [2]], expected=1.0, **F),
        fn("Follow-up: orthogonal columns of unequal length", "condition_estimate", [[3, 0], [0, 4]], expected=25 / 12, **F),
        fn("Follow-up: line through three points", "condition_estimate", LINE_X, expected=8 / math.sqrt(6), **F),
        fn("Follow-up: a regressor that hardly moves", "condition_estimate", LEVEL_X, expected=_exact(LEVEL_X), **F),
        fn("Follow-up: two signals that agree to seven digits", "condition_estimate", PAIR_X, expected=_exact(PAIR_X), **F),
    ]
    for name, (X, y) in hidden[:5] + hidden[6:]:
        t.append(fn("Follow-up: " + name[0].lower() + name[1:], "condition_estimate", X, expected=_exact(X), hidden=True, **F))
    return t
