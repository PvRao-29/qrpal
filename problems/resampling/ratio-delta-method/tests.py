import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}


def _pairs(rng, n, level_x, level_y, beta, noise_x, noise_y):
    ys = [level_y + rng.gauss(0, noise_y) for _ in range(n)]
    xs = [level_x + beta * (y - level_y) + rng.gauss(0, noise_x) for y in ys]
    return [round(x, 4) for x in xs], [round(y, 4) for y in ys]


def tests():
    rng = random.Random(4601)
    t = [
        # (1/4 - 2 * 0.5 * 0.2 / 4 * ... ) : (vx - 2 R cxy + R^2 vy) / (n my^2) = (1 - 0.2 + 0.25) / 400 = 21/8000
        fn("Worked example", "ratio_se", 1.0, 2.0, 1.0, 1.0, 0.2, 100, expected=math.sqrt(21 / 8000), **T),
        fn("Numerator exactly twice the denominator", "ratio_se", 2.0, 1.0, 4.0, 1.0, 2.0, 50, expected=0.0, **T),
        # mx = 0: the ratio's error is just the numerator's mean error over my
        fn("Zero-mean numerator", "ratio_se", 0.0, 1.0, 4.0, 9.0, 0.0, 100, expected=0.2, **T),
        fn("Denominator with mean zero", "ratio_se", 1.0, 0.0, 1.0, 1.0, 0.0, 10, expected=None, **T),
        fn("Negative correlation widens the error", "ratio_se", 3.0, 1.5, 2.0, 0.5, -0.8, 40, **T),
        fn("A billion days", "ratio_se", 0.02, 1e6, 4.0, 1e10, 1.5e4, 10 ** 9, **T),
        fn("Data: worked example", "ratio_se_from_data", [1, 2, 3, 4], [2, 3, 5, 6], expected=math.sqrt(5 / 8192), **T),
        fn("Data: one day", "ratio_se_from_data", [1.5], [2.0], expected=None, **T),
        fn("Data: volume averages to zero", "ratio_se_from_data", [1, 2, 3], [1, -2, 1], expected=None, **T),
        fn("Data: P&L exactly three times volume", "ratio_se_from_data", [3, 12, 6, 30], [1, 4, 2, 10], expected=0.0, **T),
    ]
    for i in range(3):
        mx, my = round(rng.uniform(-3, 3), 3), round(rng.choice([-1, 1]) * rng.uniform(0.5, 5), 3)
        vx, vy = round(rng.uniform(0.1, 4), 3), round(rng.uniform(0.1, 4), 3)
        cxy = round(rng.uniform(-0.9, 0.9) * math.sqrt(vx * vy), 3)
        t.append(fn(f"Random moments #{i + 1}", "ratio_se", mx, my, vx, vy, cxy, rng.randint(5, 5000), hidden=True, **T))
    xs, ys = _pairs(rng, 300, 2.0, 50.0, 0.04, 0.5, 8.0)
    t.append(fn("Data: 300 noisy days", "ratio_se_from_data", xs, ys, hidden=True, **T))
    xs, ys = _pairs(rng, 5000, 2.0e6, 1.0e6, 1.7, 30.0, 40.0)
    t.append(fn("Data: shares near a million every day", "ratio_se_from_data", xs, ys, hidden=True, **T))
    xs, ys = _pairs(rng, 40, -0.5, 3.0, -0.2, 0.3, 1.0)
    t.append(fn("Data: a losing desk", "ratio_se_from_data", xs, ys, hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: worked example", "ratio_bias", 1.0, 2.0, 1.0, 1.0, 0.2, 100, expected=3 / 4000, **F, **T),
        # (R vy - cxy) / (n my^2) = 1 / 10
        fn("Follow-up: noisy denominator, nothing else", "ratio_bias", 1.0, 1.0, 0.0, 1.0, 0.0, 10, expected=0.1, **F, **T),
        fn("Follow-up: zero-mean numerator, correlated", "ratio_bias", 0.0, 2.0, 1.0, 1.0, 0.5, 20, expected=-0.5 / 80, **F, **T),
        fn("Follow-up: denominator mean zero", "ratio_bias", 1.0, 0.0, 1.0, 1.0, 0.0, 10, expected=None, **F, **T),
    ]
    for i in range(2):
        mx, my = round(rng.uniform(-3, 3), 3), round(rng.uniform(0.5, 5), 3)
        vx, vy = round(rng.uniform(0.1, 4), 3), round(rng.uniform(0.1, 4), 3)
        cxy = round(rng.uniform(-0.9, 0.9) * math.sqrt(vx * vy), 3)
        t.append(fn(f"Follow-up: random moments #{i + 1}", "ratio_bias", mx, my, vx, vy, cxy, rng.randint(5, 500),
                    hidden=True, **F, **T))
    return t
