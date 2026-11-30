import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
F = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-12}


def _sample(rng, T, rho, beta, corr, su=0.04, sv=0.002, level=0.03, digits=7):
    """A predictive-regression sample: x_0..x_T and r_1..r_T, rounded."""
    x = [level + rng.gauss(0, sv / math.sqrt(1 - rho * rho))]
    r = []
    for _ in range(T):
        v = rng.gauss(0, sv)
        u = corr * su / sv * v + math.sqrt(1 - corr * corr) * rng.gauss(0, su)
        r.append(round(0.005 + beta * (x[-1] - level) + u, digits))
        x.append(round(level + rho * (x[-1] - level) + v, digits))
    return r, x


def tests():
    rng = random.Random(8508)
    yearly = _sample(rng, 60, 0.95, 0.0, -0.9, su=0.17, sv=0.01)
    monthly = _sample(rng, 600, 0.98, 0.5, -0.9)
    mild = _sample(rng, 120, 0.5, 1.0, 0.3)
    t = [
        fn("Uncorrelated shocks: no bias", "stambaugh_bias", 0.5, 0.0, 1.0, 50, expected=0.0, **T),
        fn("White-noise predictor, 100 periods", "stambaugh_bias", 0.0, -0.5, 1.0, 100, expected=0.005, **T),
        fn("Persistent predictor, 60 years", "stambaugh_bias", 0.9, -0.9, 1.0, 60, expected=0.0555, **T),
        fn("Units: gamma is sigma_uv / sigma_v^2", "stambaugh_bias", 0.3, 0.02, 0.05, 250, expected=-0.0608, **T),
        fn("Dividend-yield-like, monthly", "stambaugh_bias", 0.98, -0.9 * 0.04 * 0.002, 0.002, 600, hidden=True, **T),
        fn("Random parameters", "stambaugh_bias", round(rng.uniform(-0.5, 0.99), 4), round(rng.uniform(-1, 1), 4),
           round(rng.uniform(0.2, 2), 3), rng.randint(20, 2000), hidden=True, **T),
        # T = 2: rhohat = rho - 1 + v_1 v_2, so E[rhohat - rho] = -1 exactly
        fn("Exact: two periods", "exact_slope_bias", 0.5, -0.8, 2, expected=0.8, **T),
        fn("Exact: no correlation, no bias", "exact_slope_bias", 0.7, 0.0, 10, expected=0.0, **T),
        fn("Exact: persistent, seven periods", "exact_slope_bias", 0.9, -0.9, 7, **T),
        fn("Exact: white-noise predictor, nine periods", "exact_slope_bias", 0.0, -0.5, 9, hidden=True, **T),
        fn("Exact: negative rho, positive gamma", "exact_slope_bias", -0.5, 0.7, 6, hidden=True, **T),
        fn("Exact: near a unit root, twelve periods", "exact_slope_bias", 0.99, -0.95, 12, hidden=True, **T),
        fn("Exact: explosive predictor", "exact_slope_bias", 1.05, -0.9, 8, hidden=True, **T),
        fn("Exact: eighteen periods", "exact_slope_bias", 0.9, -0.9, 18, hidden=True, **T),
    ]
    t += [
        fn("Follow-up: three periods by hand", "predictive_regression", [1, 2, 4], [0, 1, 0, 2],
           expected=[-0.5, -1.5, 3.0, -4.0], **F),
        fn("Follow-up: too short", "predictive_regression", [0.1, 0.2], [1, 2, 3], expected=None, tag="Follow-up"),
        fn("Follow-up: constant predictor", "predictive_regression", [0.1, 0.2, 0.3], [1, 1, 1, 2], expected=None, tag="Follow-up"),
        fn("Follow-up: predictor with no shocks", "predictive_regression", [0.1, -0.2, 0.3, 0.0], [1, 2, 3, 4, 5],
           expected=None, tag="Follow-up"),
        fn("Follow-up: sixty years of a persistent yield", "predictive_regression", *yearly, **F),
        fn("Follow-up: fifty years of months", "predictive_regression", *monthly, hidden=True, **F),
        fn("Follow-up: a mildly persistent predictor", "predictive_regression", *mild, hidden=True, **F),
    ]
    return t
