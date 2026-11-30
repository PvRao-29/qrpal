import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}                                        # closed forms (default atol 1e-12 covers a zero gradient)
FU = {"tag": "Follow-up", "rtol": 1e-6, "atol": 1e-9}     # Newton iterations

TREND = [[1, 0], [1, 1], [1, 2], [1, 3]]                  # a column of ones and a trend; y = [0, 1, 0, 1]
ONES = [[1], [1], [1], [1]]                               # intercept only; y = [1, 1, 1, 0] has mean 3/4
TABLE = [[1, 0]] * 4 + [[1, 1]] * 4                       # a 2 x 2 table: 1 of 4 successes, then 3 of 4
TABLE_Y = [1, 0, 0, 0, 1, 1, 1, 0]
ENTROPY = -(0.75 * math.log(0.75) + 0.25 * math.log(0.25))


def _sample(rng, n, p, scale=1.0):
    """Features and noisy labels drawn from a weak logistic signal, so the two classes overlap."""
    X = [[1] + [round(scale * rng.uniform(-2, 2), 2) for _ in range(p - 1)] for _ in range(n)]
    beta = [rng.uniform(-0.8, 0.8) for _ in range(p)]
    y = [1 if rng.random() < 1 / (1 + math.exp(-sum(a * c for a, c in zip(row, beta)) / scale)) else 0 for row in X]
    return X, y


def tests():
    rng = random.Random(83)
    t = [
        fn("At b = 0 the loss is log 2", "log_loss_and_gradient", TREND, [0, 1, 0, 1], [0, 0], expected=[math.log(2), [0.0, -0.25]], **T),
        fn("One observation", "log_loss_and_gradient", [[1]], [1], [math.log(3)], expected=[math.log(4 / 3), [-0.25]], **T),
        fn("The gradient vanishes at the fitted value", "log_loss_and_gradient", ONES, [1, 1, 1, 0], [math.log(3)], expected=[ENTROPY, [0.0]], **T),
        fn("Two predictors", "log_loss_and_gradient", [[1, 0.5], [1, -1.5], [1, 2.0], [1, 0.0], [1, -0.5]], [1, 0, 1, 1, 0], [0.4, 0.8], **T),
        fn("Huge scores must not overflow", "log_loss_and_gradient", [[1000], [-1000]], [0, 1], [1], expected=[1000.0, [1000.0]], **T),
        fn("Newton: zero steps", "newton_fit", TREND, [0, 1, 0, 1], 0, expected=[0.0, 0.0], **FU),
        fn("Newton: one step from zero", "newton_fit", TREND, [0, 1, 0, 1], 1, expected=[-1.2, 0.8], **FU),
        fn("Newton: two steps", "newton_fit", TREND, [0, 1, 0, 1], 2, **FU),
        fn("Newton: intercept only gives the log-odds of the mean", "newton_fit", ONES, [1, 1, 1, 0], 20, expected=[math.log(3)], **FU),
        fn("Newton: a dummy's coefficient is the log odds ratio", "newton_fit", TABLE, TABLE_Y, 25, expected=[-math.log(3), math.log(9)], **FU),
    ]
    for i in range(3):
        n, p = rng.randint(6, 12), rng.randint(2, 4)
        X, y = _sample(rng, n, p)
        b = [round(rng.uniform(-1.5, 1.5), 3) for _ in range(p)]
        t.append(fn(f"Random data #{i + 1}", "log_loss_and_gradient", X, y, b, hidden=True, **T))
    X, y = _sample(rng, 8, 3, scale=150.0)
    t.append(fn("Random data with huge scores", "log_loss_and_gradient", X, y, [round(rng.uniform(-1.5, 1.5), 3) for _ in range(3)], hidden=True, **T))
    for steps in (1, 2, 3, 30):
        X, y = _sample(rng, rng.randint(12, 16), rng.randint(2, 3))
        t.append(fn(f"Newton: random data, {steps} step{'s' if steps > 1 else ''}", "newton_fit", X, y, steps, hidden=True, **FU))
    return t
