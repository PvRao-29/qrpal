import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
F = {"tag": "Follow-up", **T}

PHI_1 = 0.8413447460685429       # Phi(1)
PHI_1_5 = 0.9331927987311419     # Phi(1.5)


def tests():
    rng = random.Random(63)
    t = [
        fn("Two sd above on the midterm", "predict", 70, 10, 65, 15, 0.6, 90, expected=83.0, **T),
        fn("An average midterm", "predict", 70, 10, 65, 15, 0.6, 70, expected=65.0, **T),
        fn("Below average, negative correlation", "predict", 0.0, 2.0, 1.0, 0.5, -0.4, -3.0, expected=1.3, **T),
        fn("No correlation: predict the mean", "predict", 5.0, 1.0, 12.0, 4.0, 0.0, 9.0, expected=12.0, **T),
        fn("Perfect correlation: same z-score", "predict", 100.0, 20.0, 0.0, 1.0, 1.0, 130.0, expected=1.5, **T),
        fn("A fund that just had a 3-sigma year", "predict", 0.02, 0.1, 0.02, 0.1, 0.1, 0.32, expected=0.05, **T),
    ]
    for i in range(3):
        mx, my = round(rng.uniform(-50, 50), 2), round(rng.uniform(-50, 50), 2)
        sx, sy = round(rng.uniform(0.5, 20), 2), round(rng.uniform(0.5, 20), 2)
        t.append(fn(f"Random moments #{i + 1}", "predict", mx, sx, my, sy, round(rng.uniform(-0.95, 0.95), 3),
                    round(mx + rng.uniform(-3, 3) * sx, 2), hidden=True, **T))
    t += [
        fn("Follow-up: z-score shrinks by rho", "expected_z", 0.6, 2.0, expected=1.2, **F),
        fn("Follow-up: negative correlation flips the side", "expected_z", -0.25, 2.0, expected=-0.5, **F),
        fn("Follow-up: rho 0.6, two sd out", "prob_y_above_mean", 0.6, 2.0, expected=PHI_1_5, **F),
        fn("Follow-up: rho 0.8, below the mean", "prob_y_above_mean", 0.8, -0.75, expected=1 - PHI_1, **F),
        fn("Follow-up: rho -0.6, two sd out", "prob_y_above_mean", -0.6, 2.0, expected=1 - PHI_1_5, **F),
        fn("Follow-up: no correlation", "prob_y_above_mean", 0.0, 2.0, expected=0.5, **F),
        fn("Follow-up: X exactly at its mean", "prob_y_above_mean", 0.9, 0.0, expected=0.5, **F),
        fn("Follow-up: perfect correlation, above", "prob_y_above_mean", 1.0, 0.3, expected=1.0, **F),
        fn("Follow-up: perfect negative correlation, above", "prob_y_above_mean", -1.0, 0.3, expected=0.0, **F),
        fn("Follow-up: perfect correlation, exactly at the mean", "prob_y_above_mean", 1.0, 0.0, expected=None, **F),
    ]
    for i in range(2):
        t.append(fn(f"Follow-up: random z-score #{i + 1}", "expected_z", round(rng.uniform(-0.95, 0.95), 3), round(rng.uniform(-3, 3), 2), hidden=True, **F))
    for i, (lo, hi) in enumerate([(0.05, 0.5), (0.5, 0.9), (0.9, 0.995)]):
        t.append(fn(f"Follow-up: random probability #{i + 1}", "prob_y_above_mean", round(rng.choice([-1, 1]) * rng.uniform(lo, hi), 3),
                    round(rng.choice([-1, 1]) * rng.uniform(0.2, 3), 2), hidden=True, **F))
    t.append(fn("Follow-up: perfect negative correlation, below", "prob_y_above_mean", -1.0, -1.7, hidden=True, **F))
    return t
