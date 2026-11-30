import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}


def _cov(rng, n):
    """A random covariance matrix with short decimals: B B' / k rounded to 2 places, plus 0.25 on the diagonal
    (so the smallest eigenvalue stays well above zero)."""
    k = n + 3
    B = [[rng.gauss(0, 1) for _ in range(k)] for _ in range(n)]
    S = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            S[i][j] = S[j][i] = round(sum(a * b for a, b in zip(B[i], B[j])) / k, 2)
    for i in range(n):
        S[i][i] = round(S[i][i] + 0.25, 2)
    return S


def _vec(rng, n, s=2.0):
    return [round(rng.uniform(-s, s), 2) for _ in range(n)]


def _equi(n, rho):
    return [[1.0 if i == j else rho for j in range(n)] for i in range(n)]


def tests():
    rng = random.Random(606)
    F = {"tag": "Follow-up"}
    two = [[1, 0.6], [0.6, 1]]
    three = [[4, 2, -2], [2, 10, 5], [-2, 5, 6]]          # L = [[2, 0, 0], [1, 3, 0], [-1, 2, 1]]
    t = [
        fn("Two assets, correlation 0.6", "correlate", two, [1, 1], expected=[1.0, 1.4], **T),
        fn("The second draw only moves the second asset", "correlate", two, [0, 1], expected=[0.0, 0.8], **T),
        fn("Different variances", "correlate", [[4, 2], [2, 5]], [1, -1], expected=[2.0, -1.0], **T),
        fn("Uncorrelated: scale each draw by its volatility", "correlate", [[4, 0], [0, 9]], [1, 1], expected=[2.0, 3.0], **T),
        fn("Identity covariance changes nothing", "correlate", [[1, 0, 0], [0, 1, 0], [0, 0, 1]], [0.3, -1.2, 2], expected=[0.3, -1.2, 2.0], **T),
        fn("Three assets", "correlate", three, [1, -1, 2], expected=[2.0, -2.0, -1.0], **T),
        fn("One asset", "correlate", [[9]], [2], expected=[6.0], **T),
        fn("Follow-up: along the correlation", "mahalanobis", [1, 1], [0, 0], two, expected=math.sqrt(1.25), **F, **T),
        fn("Follow-up: against the correlation", "mahalanobis", [1, -1], [0, 0], two, expected=math.sqrt(5), **F, **T),
        fn("Follow-up: identity covariance gives the ordinary distance", "mahalanobis", [3, 4], [0, 0], [[1, 0], [0, 1]], expected=5.0, **F, **T),
        fn("Follow-up: uncorrelated, one standard deviation each", "mahalanobis", [3, 5], [1, 2], [[4, 0], [0, 9]], expected=math.sqrt(2), **F, **T),
        fn("Follow-up: one asset, a z-score", "mahalanobis", [7], [1], [[9]], expected=2.0, **F, **T),
        fn("Follow-up: at the mean", "mahalanobis", [0.5, -2], [0.5, -2], [[4, 2], [2, 5]], expected=0.0, **F, **T),
        fn("Follow-up: whitening undoes the correlation", "whiten", [[4, 2], [2, 5]], [2, -1], expected=[1.0, -1.0], **F, **T),
        fn("Follow-up: whitening three assets", "whiten", three, [2, -2, -1], expected=[1.0, -1.0, 2.0], **F, **T),
    ]
    for n in (3, 5, 8):
        t.append(fn(f"Random covariance, n = {n}", "correlate", _cov(rng, n), _vec(rng, n), hidden=True, **T))
    t.append(fn("Equicorrelation 0.9, six assets", "correlate", _equi(6, 0.9), _vec(rng, 6), hidden=True, **T))
    for n in (4, 7):
        t.append(fn(f"Follow-up: random distance, n = {n}", "mahalanobis", _vec(rng, n), _vec(rng, n, 0.5), _cov(rng, n), hidden=True, **F, **T))
    t.append(fn("Follow-up: equicorrelation 0.9, everything up together", "mahalanobis", [1] * 6, [0] * 6, _equi(6, 0.9),
                expected=math.sqrt(6 / 5.5), hidden=True, **F, **T))
    t.append(fn("Follow-up: equicorrelation 0.9, one up and one down", "mahalanobis", [1, -1, 0, 0, 0, 0], [0] * 6, _equi(6, 0.9),
                expected=math.sqrt(2 / 0.1), hidden=True, **F, **T))
    for n in (3, 6):
        t.append(fn(f"Follow-up: random whitening, n = {n}", "whiten", _cov(rng, n), _vec(rng, n), hidden=True, **F, **T))
    return t
