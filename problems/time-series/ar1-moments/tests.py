import random
from engine.spec import fn

T = {"rtol": 1e-9}
FU = {"tag": "Follow-up", "rtol": 1e-9}


def tests():
    rng = random.Random(41)
    t = [
        fn("Mean: c = 1, phi = 0.5", "ar1_mean", 1.0, 0.5, expected=2.0, **T),
        fn("Mean: a random walk has none", "ar1_mean", 0.3, 1.0, expected=None),
        fn("Variance: phi = 0.6, sigma = 2", "ar1_variance", 0.6, 2.0, expected=6.25, **T),
        fn("Variance of white noise", "ar1_variance", 0.0, 1.5, expected=2.25, **T),
        fn("Autocorrelation at lag 3", "ar1_autocorr", 0.5, 3, expected=0.125, **T),
        fn("Negative phi alternates in sign", "ar1_autocorr", -0.8, 3, expected=-0.512, **T),
        fn("Lag 0 is always 1", "ar1_autocorr", 0.3, 0, expected=1.0, **T),
        fn("Explosive: no autocorrelation", "ar1_autocorr", 1.2, 2, expected=None),
        # hidden parameter sets (negative phi on purpose: catches 1 - phi vs 1 - phi^2 and |phi|^h)
        fn("Random mean", "ar1_mean", round(rng.uniform(-3, 3), 3), round(rng.uniform(-0.95, -0.2), 3), hidden=True, **T),
        fn("Random variance", "ar1_variance", round(rng.uniform(-0.95, -0.2), 3), round(rng.uniform(0.2, 3), 3), hidden=True, **T),
        fn("Random autocorrelation", "ar1_autocorr", round(rng.uniform(-0.95, -0.2), 3), 2 * rng.randint(1, 5) + 1, hidden=True, **T),
        fn("phi = -1 is not stationary", "ar1_variance", -1.0, 1.0, expected=None, hidden=True),

        fn("Follow-up: half-life at phi = 0.5", "half_life", 0.5, expected=1.0, **FU),
        fn("Follow-up: half-life shorter than one step", "half_life", 0.25, expected=0.5, **FU),
        fn("Follow-up: no half-life for negative phi", "half_life", -0.5, expected=None, tag="Follow-up"),
        fn("Follow-up: forecast decays toward the mean", "forecast", 0.0, 0.5, 8.0, 3, expected=1.0, **FU),
        fn("Follow-up: forecast from the mean stays there", "forecast", 2.0, 0.5, 4.0, 10, expected=4.0, **FU),
        fn("Follow-up: random walk with drift", "forecast", 0.5, 1.0, 10.0, 4, expected=12.0, **FU),
        fn("Follow-up: random half-life", "half_life", round(rng.uniform(0.5, 0.99), 3), hidden=True, **FU),
        fn("Follow-up: a random walk never comes back", "half_life", 1.0, expected=None, tag="Follow-up", hidden=True),
        fn("Follow-up: explosive phi has no half-life", "half_life", 1.25, expected=None, tag="Follow-up", hidden=True),
        fn("Follow-up: random forecast, negative phi", "forecast", round(rng.uniform(-3, 3), 3), round(rng.uniform(-0.95, -0.2), 3),
           round(rng.uniform(-5, 5), 3), rng.randint(2, 9), hidden=True, **FU),
        fn("Follow-up: unit root with random drift", "forecast", round(rng.uniform(-3, 3), 3), 1.0,
           round(rng.uniform(-5, 5), 3), rng.randint(5, 40), hidden=True, **FU),
        fn("Follow-up: explosive forecast", "forecast", 1.0, 2.0, 1.0, 3, expected=15.0, hidden=True, **FU),
    ]
    return t
