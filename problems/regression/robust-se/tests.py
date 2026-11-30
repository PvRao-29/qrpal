import math
import random
from engine.spec import fn

T = {"rtol": 1e-6, "atol": 1e-9}
F = {"tag": "Follow-up", **T}

FIVE_X = [[1], [2], [3], [4], [5]]
FIVE_Y = [2, 4, 5, 4, 5]
FACT_X = [[-1, -1], [-1, 1], [1, -1], [1, 1]]
FACT_Y = [1, 2, 4, 9]
GROUP_X = [[0], [0], [1], [1], [1]]                    # a dummy regressor: the slope is a difference of two means
GROUP_Y = [1, 3, 4, 6, 11]
FAN_X = [[1], [2], [3], [4], [5], [6], [7], [8]]       # the scatter widens as x grows
FAN_Y = [1.1, 1.9, 3.3, 3.6, 5.9, 4.8, 8.6, 5.9]
RUNS_Y = [1.6, 2.5, 3.4, 3.7, 4.4, 5.2, 7.1, 8.3]      # residuals come in runs: + + + - - - + +
ZIGZAG_Y = [1.5, 1.5, 3.5, 3.5, 5.5, 5.5, 7.5, 7.5]    # residuals alternate in sign


def _hetero(rng, n, k, power):
    """Error standard deviation proportional to |x_1|^power."""
    beta = [rng.uniform(-2, 2) for _ in range(k + 1)]
    X, y = [], []
    for _ in range(n):
        row = [round(rng.gauss(0, 1), 3) for _ in range(k)]
        X.append(row)
        y.append(round(beta[0] + sum(b * v for b, v in zip(beta[1:], row)) + rng.gauss(0, 1) * abs(row[0]) ** power, 3))
    return X, y


def _ar1(rng, n, k, phi_x, phi_e):
    """Persistent regressors and persistent errors, in time order."""
    beta = [rng.uniform(-1, 1) for _ in range(k + 1)]
    x = [rng.gauss(0, 1) for _ in range(k)]
    e = rng.gauss(0, 1)
    X, y = [], []
    for _ in range(n):
        x = [phi_x * v + math.sqrt(1 - phi_x * phi_x) * rng.gauss(0, 1) for v in x]
        e = phi_e * e + math.sqrt(1 - phi_e * phi_e) * rng.gauss(0, 1)
        row = [round(v, 3) for v in x]
        X.append(row)
        y.append(round(beta[0] + sum(b * v for b, v in zip(beta[1:], row)) + e, 3))
    return X, y


def _overlap(rng, n, h):
    """A slow signal and the overlapping h-day return that follows it, sampled every day."""
    days = n + h
    s, sig, r = rng.gauss(0, 1), [], []
    for _ in range(days):
        s = 0.9 * s + math.sqrt(1 - 0.81) * rng.gauss(0, 1)
        sig.append(s)
        r.append(0.05 * s + rng.gauss(0, 1))
    X = [[round(sig[t], 3)] for t in range(n)]
    y = [round(sum(r[t + 1:t + 1 + h]), 3) for t in range(n)]
    return X, y


def tests():
    rng = random.Random(65)
    t = [
        fn("Five points", "robust_se", FIVE_X, FIVE_Y, expected=[math.sqrt(0.5496), math.sqrt(0.0344)], **T),
        fn("Orthogonal 2x2 design: equal squared residuals", "robust_se", FACT_X, FACT_Y, expected=[0.5, 0.5, 0.5], **T),
        fn("A dummy regressor: two group means", "robust_se", GROUP_X, GROUP_Y,
           expected=[math.sqrt(0.5), math.sqrt(0.5 + 26 / 9)], **T),
        fn("A perfect fit", "robust_se", [[0], [1], [2], [3]], [3, 1, -1, -3], expected=[0.0, 0.0], **T),
        fn("Scatter that widens with x", "robust_se", FAN_X, FAN_Y, **T),
    ]
    for i, (n, k, power) in enumerate([(30, 1, 1.0), (60, 3, 1.5), (120, 4, 1.0), (200, 2, 0.0)]):
        X, y = _hetero(rng, n, k, power)
        t.append(fn(f"Random design #{i + 1} (n={n}, k={k})", "robust_se", X, y, hidden=True, **T))

    t += [
        fn("Follow-up: zero lags is HC0", "newey_west_se", FIVE_X, FIVE_Y, 0, expected=[math.sqrt(0.5496), math.sqrt(0.0344)], **F),
        fn("Follow-up: five points, one lag", "newey_west_se", FIVE_X, FIVE_Y, 1, expected=[math.sqrt(0.4344), math.sqrt(0.0272)], **F),
        fn("Follow-up: residuals in runs, two lags", "newey_west_se", FAN_X, RUNS_Y, 2, **F),
        fn("Follow-up: residuals that alternate, one lag", "newey_west_se", FAN_X, ZIGZAG_Y, 1, **F),
        fn("Follow-up: the largest possible lag", "newey_west_se", FAN_X, FAN_Y, 7, **F),
        fn("Follow-up: a dummy regressor, three lags", "newey_west_se", GROUP_X, GROUP_Y, 3, **F),
    ]
    for i, (n, k, phi_x, phi_e, lags) in enumerate([(60, 1, 0.7, 0.7, 3), (150, 2, 0.5, 0.8, 5), (250, 3, 0.8, 0.3, 8)]):
        X, y = _ar1(rng, n, k, phi_x, phi_e)
        t.append(fn(f"Follow-up: persistent errors #{i + 1} (n={n}, k={k}, lags={lags})", "newey_west_se", X, y, lags, hidden=True, **F))
    X, y = _overlap(rng, 120, 5)
    t.append(fn("Follow-up: overlapping 5-day returns, four lags", "newey_west_se", X, y, 4, hidden=True, **F))
    t.append(fn("Follow-up: overlapping 5-day returns, zero lags", "newey_west_se", X, y, 0, hidden=True, **F))
    return t
