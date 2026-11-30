import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}
PNL = [5, 7, 9, 9, 10, 11, 11, 13, 15]        # mean 10, sum of squared deviations 72, so s^2 = 9 and s / sqrt(n) = 1


def tests():
    rng = random.Random(1201)
    t = [
        fn("Nine P&L numbers: variance", "sample_variance", PNL, expected=9.0, **T),
        fn("Nine P&L numbers: standard error", "standard_error", PNL, expected=1.0, **T),
        fn("Nine P&L numbers: z-scores", "z_scores", PNL,
           expected=[-5 / 3, -1.0, -1 / 3, -1 / 3, 0.0, 1 / 3, 1 / 3, 1.0, 5 / 3], **T),
        fn("Two points: variance", "sample_variance", [1, 3], expected=2.0, **T),
        fn("One value: variance is undefined", "sample_variance", [4.2], expected=None),
        fn("One value: no standard error", "standard_error", [4.2], expected=None),
        fn("No spread: z-scores are undefined", "z_scores", [7, 7, 7, 7], expected=None),
    ]
    small = [round(rng.gauss(-0.3, 2.0), 3) for _ in range(7)]
    big = [round(rng.gauss(12.0, 0.5), 3) for _ in range(60)]
    t += [
        fn("Random sample of 7: z-scores", "z_scores", small, hidden=True, **T),
        fn("Random sample of 60: standard error", "standard_error", big, hidden=True, **T),
        fn("Random sample of 60: z-scores", "z_scores", big, hidden=True, **T),
    ]

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: a spread, X minus Y", "var_of_linear", 4, 9, 3, 1, -1, expected=7.0, **F, **T),
        fn("Follow-up: half and half, correlation 0.5", "var_of_linear", 1, 1, 0.5, 0.5, 0.5, expected=0.75, **F, **T),
        fn("Follow-up: a perfect hedge", "var_of_linear", 1, 4, 2, 2, -1, expected=0.0, **F, **T),
        fn("Follow-up: mean of four independent", "var_of_mean", 2, 4, 0, expected=1.0, **F, **T),
        fn("Follow-up: mean of 100, correlation 0.5", "var_of_mean", 1, 100, 0.5, expected=0.505, **F, **T),
        fn("Follow-up: as negative as three can be", "var_of_mean", 2, 3, -0.5, expected=0.0, **F, **T),
    ]
    for i in range(2):
        vx, vy = round(rng.uniform(0.5, 9), 3), round(rng.uniform(0.5, 9), 3)
        cov = round(rng.uniform(-0.9, 0.9) * math.sqrt(vx * vy), 3)
        t.append(fn(f"Follow-up: random weights #{i + 1}", "var_of_linear", vx, vy, cov,
                    round(rng.uniform(-3, 3), 2), round(rng.uniform(-3, 3), 2), hidden=True, **F, **T))
    for i in range(2):
        n = rng.randint(2, 400)
        t.append(fn(f"Follow-up: random average #{i + 1}", "var_of_mean", round(rng.uniform(0.2, 5), 3), n,
                    round(rng.uniform(-1 / (n - 1), 0.95), 4), hidden=True, **F, **T))
    return t
