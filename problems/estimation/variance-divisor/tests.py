import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-15}


def tests():
    rng = random.Random(4503)
    t = [
        fn("n - 1 is unbiased", "divisor_risk", 10, 9, 1.0, expected=[0.0, 2 / 9, 2 / 9], **T),
        fn("Dividing by n", "divisor_risk", 10, 10, 1.0, expected=[-0.1, 0.18, 0.19], **T),
        fn("Dividing by n + 1", "divisor_risk", 10, 11, 1.0, expected=[-2 / 11, 18 / 121, 2 / 11], **T),
        fn("A single observation", "divisor_risk", 1, 1, 2.5, expected=[-2.5, 0.0, 6.25], **T),
        fn("Two observations, sigma2 = 4", "divisor_risk", 2, 1, 4.0, expected=[0.0, 32.0, 32.0], **T),
        fn("A divisor that is far too small", "divisor_risk", 5, 2, 1.0, expected=[1.0, 2.0, 3.0], **T),
        # bias -sigma2 / n: (n - 1) / d - 1 has only four correct digits here
        fn("A trillion observations", "divisor_risk", 10 ** 12, 10 ** 12, 1.0,
           expected=[-1e-12, 2 * (10 ** 12 - 1) / 1e24, 1e-24 + 2 * (10 ** 12 - 1) / 1e24], **T),
    ]
    for i in range(4):
        n = rng.randint(2, 100)
        d = rng.choice([n - 1, n, n + 1, round(rng.uniform(0.5, 2) * n, 2)])
        t.append(fn(f"Random case, hidden #{i + 1}", "divisor_risk", n, d, round(10 ** rng.uniform(-3, 3), 4),
                    hidden=True, **T))
    t.append(fn("Huge n, dividing by n + 1, hidden", "divisor_risk", 10 ** 9, 10 ** 9 + 1, 3.0, hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: kurtosis 3 is the normal case", "divisor_risk_general", 10, 11, 1.0, 3.0,
           expected=[-2 / 11, 18 / 121, 2 / 11], **F, **T),
        fn("Follow-up: heavy tails", "divisor_risk_general", 20, 19, 1.0, 9.0, **F, **T),
        fn("Follow-up: a coin flip has kurtosis 1", "divisor_risk_general", 4, 3, 1.0, 1.0, expected=[0.0, 1 / 6, 1 / 6], **F, **T),
        fn("Follow-up: normal data want n + 1", "best_divisor", 10, 3.0, expected=11.0, **F, **T),
        fn("Follow-up: kurtosis 1 wants n - 1 + 2/n", "best_divisor", 4, 1.0, expected=3.5, **F, **T),
        fn("Follow-up: heavy tails want a bigger divisor", "best_divisor", 20, 9.0, expected=26.7, **F, **T),
        fn("Follow-up: one observation", "best_divisor", 1, 3.0, expected=None, **F),
    ]
    for i in range(4):
        n = rng.randint(2, 120)
        kurt = round(rng.uniform(1, 30), 3)
        t.append(fn(f"Follow-up: best divisor, hidden #{i + 1}", "best_divisor", n, kurt, hidden=True, **F, **T))
        t.append(fn(f"Follow-up: risk, hidden #{i + 1}", "divisor_risk_general", n, n + rng.randint(-1, 3),
                    round(rng.uniform(0.1, 10), 3), kurt, hidden=True, **F, **T))
    return t
