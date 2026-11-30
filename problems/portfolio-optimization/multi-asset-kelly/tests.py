import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
MU, C, RF = [0.08, 0.10], [[0.04, 0], [0, 0.09]], 0.02
H = 0.06 ** 2 / 0.04 + 0.08 ** 2 / 0.09          # squared max Sharpe, by hand


def _cov(rng, n):
    vol = [rng.uniform(0.1, 0.4) for _ in range(n)]
    load = [rng.uniform(-0.2, 0.9) for _ in range(n)]
    c = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            rho = 1.0 if i == j else 0.8 * load[i] * load[j]
            c[i][j] = c[j][i] = round(vol[i] * vol[j] * rho, 6)
    return c


def tests():
    rng = random.Random(9712)
    C6 = _cov(rng, 6)
    MU6 = [round(rng.uniform(0.0, 0.12), 4) for _ in range(6)]
    t = [
        fn("Growth: one asset, fully invested", "growth_rate", [1, 0], MU, C, RF, expected=0.06, **T),
        fn("Growth: all cash", "growth_rate", [0, 0], MU, C, RF, expected=0.02, **T),
        fn("Growth: levered", "growth_rate", [2.0, 1.0], MU, C, RF, **T),
        fn("Kelly weights: uncorrelated assets", "kelly_weights", MU, C, RF, expected=[1.5, 0.08 / 0.09], **T),
        fn("Kelly weights: correlated assets", "kelly_weights", [0.06, 0.05, 0.07],
           [[0.04, 0.012, 0.0], [0.012, 0.0225, 0.009], [0.0, 0.009, 0.0625]], 0.01, **T),
        fn("Kelly weights: a repeated asset", "kelly_weights", [0.06, 0.06], [[0.04, 0.04], [0.04, 0.04]], 0.0, expected=None),
        fn("Full Kelly growth", "fractional_kelly_growth", MU, C, RF, 1.0, expected=RF + H / 2, **T),
        fn("Half Kelly growth", "fractional_kelly_growth", MU, C, RF, 0.5, expected=RF + 0.375 * H, **T),
        fn("Double Kelly: no excess growth", "fractional_kelly_growth", MU, C, RF, 2.0, expected=RF, **T),
        fn("Triple Kelly: below cash", "fractional_kelly_growth", MU, C, RF, 3.0, expected=RF - 1.5 * H, **T),
    ]
    t += [
        fn("Kelly weights: six assets", "kelly_weights", MU6, C6, 0.015, hidden=True, **T),
        fn("Growth: six assets at their Kelly weights", "fractional_kelly_growth", MU6, C6, 0.015, 1.0, hidden=True, **T),
        fn("Quarter Kelly, six assets", "fractional_kelly_growth", MU6, C6, 0.015, 0.25, hidden=True, **T),
        fn("Kelly weights: assets below cash are shorted", "kelly_weights", [0.0, 0.01, 0.03], _cov(rng, 3), 0.03, hidden=True, **T),
        fn("Growth: random weights", "growth_rate", [round(rng.uniform(-1, 2), 3) for _ in range(6)], MU6, C6, 0.015, hidden=True, **T),
    ]
    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: full Kelly halves with probability 1/2", "drawdown_probability", MU, C, 0.0, 1.0, 0.5, expected=0.5, **F, **T),
        fn("Follow-up: half Kelly halves with probability 1/8", "drawdown_probability", MU, C, 0.0, 0.5, 0.5, expected=0.125, **F, **T),
        fn("Follow-up: full Kelly loses 90% with probability 1/10", "drawdown_probability", MU6, C6, 0.0, 1.0, 0.1, expected=0.1, **F, **T),
        fn("Follow-up: double Kelly hits every level", "drawdown_probability", MU, C, 0.0, 2.0, 0.5, expected=1.0, **F, **T),
        fn("Follow-up: positive rate", "drawdown_probability", MU, C, RF, 0.5, 0.5, **F, **T),
        fn("Follow-up: no risk, positive rate", "drawdown_probability", MU, C, RF, 0.0, 0.5, expected=0.0, **F, **T),
        fn("Follow-up: no risk, negative rate", "drawdown_probability", MU, C, -0.01, 0.0, 0.5, expected=1.0, **F, **T),
        fn("Follow-up: no excess return anywhere", "drawdown_probability", [0.03, 0.03], C, 0.03, 1.0, 0.8, expected=0.0, **F, **T),
        fn("Follow-up: not positive definite", "drawdown_probability", [0.06, 0.06], [[0.04, 0.04], [0.04, 0.04]], 0.0, 1.0, 0.5,
           expected=None, **F),
        fn("Follow-up: six assets, 1.5 Kelly, positive rate", "drawdown_probability", MU6, C6, 0.015, 1.5, 0.7, hidden=True, **F, **T),
        fn("Follow-up: negative rate, small fraction", "drawdown_probability", MU6, C6, -0.02, 0.1, 0.9, hidden=True, **F, **T),
    ]
    return t
