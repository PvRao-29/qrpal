import random
from engine.spec import fn

T = {"rtol": 1e-9}
FU = {"tag": "Follow-up", "rtol": 1e-9}

Y = [1, 2, 3, 4]
PRED = [1.5, 1.5, 3.5, 3.5]
RETS = [0.01, -0.02, 0.015, -0.005]              # four daily returns
FCST = [0.02, 0.01, -0.01, 0.01]                 # a forecast that gets the sign wrong three times


def _pair(rng, n, level, spread, skill, noise):
    """Outcomes around `level`, and forecasts that track them with slope `skill` plus noise."""
    y = [round(level + rng.gauss(0, spread), 3) for _ in range(n)]
    pred = [round(level + skill * (v - level) + rng.gauss(0, noise), 3) for v in y]
    return y, pred


def tests():
    rng = random.Random(113)
    t = [
        fn("MSE of the example", "mse", Y, PRED, expected=0.25, **T),
        fn("MAE of the example", "mae", Y, PRED, expected=0.5, **T),
        fn("A perfect forecast", "mse", [3, -1, 4], [3, -1, 4], expected=0.0, **T),
        fn("One large miss: MSE", "mse", [0, 0, 0, 10], [0, 0, 0, 0], expected=25.0, **T),
        fn("One large miss: MAE", "mae", [0, 0, 0, 10], [0, 0, 0, 0], expected=2.5, **T),
        fn("R-squared of the example", "r2_score", Y, PRED, expected=0.8, **T),
        fn("Forecasting the mean scores zero", "r2_score", [1, 2, 3], [2, 2, 2], expected=0.0, **T),
        fn("Worse than the mean is negative", "r2_score", [1, 2, 3], [3, 2, 1], expected=-3.0, **T),
        fn("Perfectly correlated but twice too large", "r2_score", [1, 2, 3], [2, 4, 6], expected=-6.0, **T),
        fn("Constant outcomes: undefined", "r2_score", [5, 5, 5], [4, 5, 6], expected=None),
        fn("Out of sample against a zero benchmark", "oos_r2", [1, 2, 3], [1.5, 2, 2.5], 0, expected=27 / 28, **FU),
        fn("Benchmark equal to the test mean", "oos_r2", [1, 2, 3], [1.5, 2, 2.5], 2, expected=0.75, **FU),
        fn("Daily returns: the forecast loses to zero", "oos_r2", RETS, FCST, 0, expected=-22 / 15, **FU),
        fn("Benchmark is exact: undefined", "oos_r2", [2, 2], [1, 3], 2, expected=None, tag="Follow-up"),
    ]
    y, pred = _pair(rng, 12, 5.0, 2.0, 0.8, 0.7)
    t.append(fn("Random data: MSE", "mse", y, pred, hidden=True, **T))
    y, pred = _pair(rng, 15, -1.0, 3.0, 0.5, 1.5)
    t.append(fn("Random data: MAE", "mae", y, pred, hidden=True, **T))
    y, pred = _pair(rng, 20, 4.0, 1.0, 0.9, 0.4)
    t.append(fn("Random data: R-squared with skill", "r2_score", y, pred, hidden=True, **T))
    y, pred = _pair(rng, 30, 10.0, 2.0, 0.1, 2.5)
    t.append(fn("Random data: R-squared of a noisy forecast", "r2_score", y, pred, hidden=True, **T))
    y, pred = _pair(rng, 40, 0.0, 1.0, 1.6, 0.3)
    t.append(fn("Random data: R-squared of an overconfident forecast", "r2_score", y, pred, hidden=True, **T))
    for i, (level, bench) in enumerate([(0.4, 0.0), (3.0, 2.6), (-1.5, -1.2)]):
        y, pred = _pair(rng, 25, level, 1.0, 0.3, 0.6)
        t.append(fn(f"Random data: out-of-sample R-squared #{i + 1}", "oos_r2", y, pred, bench, hidden=True, **FU))
    return t
