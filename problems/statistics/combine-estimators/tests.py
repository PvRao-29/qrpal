import random
from engine.spec import fn

T = {"rtol": 1e-9}


def tests():
    rng = random.Random(404)
    t = [
        fn("Equal risk, correlation 0.5", "best_weight", 1, 1, 0.5, expected=[0.5, 0.75], **T),
        fn("Independent, one twice as noisy", "best_weight", 1, 2, 0, expected=[0.8, 0.8], **T),
        fn("Independent and equal", "best_weight", 1, 1, 0, expected=[0.5, 0.5], **T),
        fn("Correlation above s1 / s2", "best_weight", 1, 3, 0.5, expected=[15 / 14, 27 / 28], **T),
        fn("Perfectly correlated, different sds", "best_weight", 1, 2, 1, expected=[2.0, 0.0], **T),
        fn("Perfectly anti-correlated", "best_weight", 3, 1, -1, expected=[0.25, 0.0], **T),
        fn("Perfectly correlated, equal sds", "best_weight", 2, 2, 1, expected=None),
    ]
    for i in range(4):
        s1, s2 = round(rng.uniform(0.2, 5), 3), round(rng.uniform(0.2, 5), 3)
        t.append(fn(f"Random pair #{i + 1}", "best_weight", s1, s2, round(rng.uniform(-0.95, 0.95), 3), hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: variances 1 and 4", "inverse_variance", [1, 4], expected=[[0.8, 0.2], 0.8], **F, **T),
        fn("Follow-up: four equal estimators", "inverse_variance", [2, 2, 2, 2], expected=[[0.25, 0.25, 0.25, 0.25], 0.5], **F, **T),
        fn("Follow-up: variances 1, 2, 4", "inverse_variance", [1, 2, 4], expected=[[4 / 7, 2 / 7, 1 / 7], 4 / 7], **F, **T),
        fn("Follow-up: a single estimator", "inverse_variance", [3.5], expected=[[1.0], 3.5], **F, **T),
    ]
    for i, n in enumerate((3, 6, 12)):
        t.append(fn(f"Follow-up: random variances #{i + 1}", "inverse_variance",
                    [round(rng.uniform(0.05, 9), 3) for _ in range(n)], hidden=True, **F, **T))
    return t
