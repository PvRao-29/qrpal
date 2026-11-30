import random
from engine.spec import fn

T = {"rtol": 1e-9}


def _gamma(rng, n, k, theta):
    return [float(f"{rng.gammavariate(k, theta):.6g}") for _ in range(n)]


def _beta(rng, n, a, b):
    return [float(f"{rng.betavariate(a, b):.6g}") for _ in range(n)]


def tests():
    rng = random.Random(4501)
    t = [
        fn("Four points", "gamma_moments", [1, 2, 3, 4], expected=[5.0, 0.5], **T),           # m = 2.5, v = 1.25
        fn("Two points", "gamma_moments", [2, 4], expected=[9.0, 1 / 3], **T),                 # m = 3, v = 1
        fn("A skewed sample", "gamma_moments", [0.2, 0.5, 0.9, 1.4, 3.0], **T),
        fn("A single observation", "gamma_moments", [3.7], expected=None),
        fn("No spread", "gamma_moments", [0.1, 0.1, 0.1], expected=None),
        fn("Empty", "gamma_moments", [], expected=None),
        # mean 1e8, variance 2/3: mean(x^2) - m^2 has no correct digits left here
        fn("Large mean, small spread", "gamma_moments", [1e8 - 1, 1e8, 1e8 + 1], expected=[1.5e16, 2 / 3 / 1e8], **T),
        fn("Tiny values", "gamma_moments", [2e-90, 4e-90], expected=[9.0, 1e-90 / 3], **T),
    ]
    for i, (n, k, th) in enumerate(((30, 2.0, 1.5), (200, 0.4, 10.0), (1000, 25.0, 0.02), (12, 7.0, 3e40))):
        t.append(fn(f"Gamma sample, hidden #{i + 1}", "gamma_moments", _gamma(rng, n, k, th), hidden=True, **T))
    t.append(fn("Prices near 5000", "gamma_moments", [5000 + round(rng.gauss(0, 0.01), 4) for _ in range(50)],
                hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: symmetric sample", "beta_moments", [0.25, 0.75], expected=[1.5, 1.5], **F, **T),   # m = 1/2, v = 1/16, s = 3
        fn("Follow-up: three points", "beta_moments", [0.5, 0.25, 0.75], expected=[2.5, 2.5], **F, **T),  # v = 1/24, s = 5
        fn("Follow-up: only 0s and 1s fit no beta", "beta_moments", [0, 1, 1, 0], expected=None, **F),
        fn("Follow-up: a skewed sample", "beta_moments", [0.02, 0.05, 0.11, 0.07, 0.3], **F, **T),
    ]
    for i, (n, a, b) in enumerate(((40, 2.0, 5.0), (500, 0.5, 0.5), (25, 30.0, 3.0))):
        t.append(fn(f"Follow-up: beta sample, hidden #{i + 1}", "beta_moments", _beta(rng, n, a, b), hidden=True, **F, **T))
    return t
