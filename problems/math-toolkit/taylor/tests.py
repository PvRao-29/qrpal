import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(106)
    t = [
        fn("Degree zero", "exp_taylor", 1.0, 0, expected=1.0, **T),
        fn("Degree one", "exp_taylor", 0.05, 1, expected=1.05, **T),
        fn("Degree two at 1", "exp_taylor", 1.0, 2, expected=2.5, **T),
        fn("Degree four at 1", "exp_taylor", 1.0, 4, expected=65 / 24, **T),
        fn("Negative x", "exp_taylor", -0.5, 3, expected=29 / 48, **T),
        fn("At zero", "exp_taylor", 0.0, 7, expected=1.0, **T),
        fn("Error below 0.005 at x = 1", "terms_needed", 1.0, 0.005, expected=5),
        fn("Small x needs few terms", "terms_needed", 0.1, 0.001, expected=2),
        fn("Already close enough", "terms_needed", -5.0, 1.5, expected=0),
        # the first omitted term (0.089) is below eps at degree 5, but the true error there is 0.122
        fn("The tail is more than its first term", "terms_needed", 2.0, 0.1, expected=6),
        fn("Six decimals at x = 1", "terms_needed", 1.0, 1e-6, expected=9),
        fn("x = 0 is exact at once", "terms_needed", 0.0, 1e-8, expected=0),
    ]
    for i in range(3):
        t.append(fn(f"Random x and degree #{i + 1}", "exp_taylor", round(rng.uniform(-4, 4), 2), rng.randint(2, 12),
                    hidden=True, **T))
    t.append(fn("High degree, large x", "exp_taylor", 9.5, 50, hidden=True, **T))
    # every (x, eps) below was checked to leave a margin of more than 5% on both sides of eps
    for i, (x, eps) in enumerate([(2.5, 1e-4), (-3.2, 1e-3), (5.0, 1e-6), (-1.3, 1e-8), (0.4, 1e-5)]):
        t.append(fn(f"Terms needed, hidden #{i + 1}", "terms_needed", x, eps, hidden=True))

    t += [
        fn("Follow-up: square root, first order", "binomial_approx", 0.5, 0.02, 1, expected=1.01, **T, **F),
        fn("Follow-up: square root, second order", "binomial_approx", 0.5, 0.02, 2, expected=1.00995, **T, **F),
        fn("Follow-up: tenth power of 0.98", "binomial_approx", 10, -0.02, 2, expected=0.818, **T, **F),
        fn("Follow-up: reciprocal", "binomial_approx", -1, 0.05, 2, expected=0.9525, **T, **F),
        fn("Follow-up: order zero", "binomial_approx", 3.7, 0.2, 0, expected=1.0, **T, **F),
        fn("Follow-up: a cube is its own expansion", "binomial_approx", 3, 0.5, 4, expected=3.375, **T, **F),
        fn("Follow-up: inverse square root, fourth order", "binomial_approx", -0.5, 0.1, 4, **T, **F),
    ]
    for i in range(4):
        t.append(fn(f"Follow-up: random exponent #{i + 1}", "binomial_approx", round(rng.uniform(-6, 12), 2),
                    round(rng.uniform(-0.4, 0.4), 3), rng.randint(1, 4), hidden=True, **T, **F))
    return t
