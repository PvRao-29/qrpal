import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}
F = {"tag": "Follow-up", **T}

FIVE_X = [1, 2, 3, 4, 5]
FIVE_Y = [2, 4, 5, 4, 5]


def _cloud(rng, n, a, b, noise, centre=0.0):
    x = [round(centre + rng.uniform(-5, 5), 2) for _ in range(n)]
    y = [round(a + b * v + rng.gauss(0, noise), 2) for v in x]
    return x, y


def tests():
    rng = random.Random(62)
    t = [
        fn("Five points", "residuals", FIVE_X, FIVE_Y, expected=[-0.8, 0.6, 1.0, -0.6, -0.2], **T),
        fn("Points exactly on a line", "residuals", [0, 1, 2, 3], [3, 1, -1, -3], expected=[0.0, 0.0, 0.0, 0.0], **T),
        fn("Three points, flat fit", "residuals", [0, 1, 2], [0, 1, 0], expected=[-1 / 3, 2 / 3, -1 / 3], **T),
        fn("Two points always fit exactly", "residuals", [1, 3], [2, 8], expected=[0.0, 0.0], **T),
        fn("Every y the same", "residuals", [1, 2, 4, 8], [5, 5, 5, 5], expected=[0.0, 0.0, 0.0, 0.0], **T),
        fn("Every x the same", "residuals", [2, 2, 2], [1, 2, 3], expected=None, **T),
    ]
    for i, (n, a, b, noise, centre) in enumerate([(8, 1.0, 2.0, 1.0, 0.0), (40, -3.0, 0.4, 2.0, 10.0), (200, 20.0, -1.5, 5.0, -30.0)]):
        x, y = _cloud(rng, n, a, b, noise, centre)
        t.append(fn(f"Random cloud #{i + 1}", "residuals", x, y, hidden=True, **T))
    t += [
        fn("Follow-up: five points, slope through the origin", "slope_through_origin", FIVE_X, FIVE_Y, expected=1.2, **F),
        fn("Follow-up: five points, the two sums", "residual_checks", FIVE_X, FIVE_Y, expected=[2.0, 0.0], **F),
        fn("Follow-up: a line through the origin fits exactly", "residual_checks", [1, 2, 3], [2, 4, 6], expected=[0.0, 0.0], **F),
        fn("Follow-up: a flat line away from zero", "slope_through_origin", [1, 2, 3], [6, 6, 6], expected=18 / 7, **F),
        fn("Follow-up: a flat line away from zero, the two sums", "residual_checks", [1, 2, 3], [6, 6, 6], expected=[18 / 7, 0.0], **F),
        fn("Follow-up: x centred at zero", "residual_checks", [-1, 0, 1], [1, 2, 6], expected=[9.0, 0.0], **F),
        fn("Follow-up: every x is zero", "slope_through_origin", [0, 0, 0], [1, 2, 3], expected=None, **F),
        fn("Follow-up: every x is zero, the two sums", "residual_checks", [0, 0, 0], [1, 2, 3], expected=None, **F),
        fn("Follow-up: a constant x is fine without an intercept", "slope_through_origin", [2, 2, 2], [1, 2, 3], expected=1.0, **F),
    ]
    for i, (n, a, b, noise, centre) in enumerate([(10, 0.0, 1.5, 1.0, 0.0), (60, 4.0, -0.7, 2.0, 3.0), (150, -8.0, 0.2, 3.0, -6.0)]):
        x, y = _cloud(rng, n, a, b, noise, centre)
        if i != 1:
            t.append(fn(f"Follow-up: random cloud #{i + 1}, slope", "slope_through_origin", x, y, hidden=True, **F))
        t.append(fn(f"Follow-up: random cloud #{i + 1}, the two sums", "residual_checks", x, y, hidden=True, **F))
    return t
