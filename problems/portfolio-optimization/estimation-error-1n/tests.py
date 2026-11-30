import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
MU, C = [0.01, 0.005], [[0.0025, 0], [0, 0.0016]]
TH2 = 0.04 + 0.015625                    # theta^2 = sum (mu_i / s_i)^2, by hand
THE = 0.015 ** 2 / 0.0041                # squared Sharpe of the equal-weighted portfolio


def _cov(rng, n):
    vol = [rng.uniform(0.03, 0.08) for _ in range(n)]
    load = [rng.uniform(0.2, 0.9) for _ in range(n)]
    c = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            rho = 1.0 if i == j else 0.8 * load[i] * load[j]
            c[i][j] = c[j][i] = round(vol[i] * vol[j] * rho, 8)
    return c


def tests():
    rng = random.Random(9713)
    C6 = _cov(rng, 6)
    MU6 = [round(rng.uniform(0.002, 0.01), 5) for _ in range(6)]
    C8 = _cov(rng, 8)
    MU8 = [round(rng.uniform(-0.002, 0.012), 5) for _ in range(8)]
    t = [
        fn("Plug-in, two assets, 100 periods", "plugin_utility", MU, C, 2, 100, expected=(TH2 - 2 / 100) / 4, **T),
        fn("Equal weights, two assets", "equal_weight_utility", MU, C, 2, expected=THE / 4, **T),
        fn("Breakeven, two assets", "breakeven_obs", MU, C, expected=2678),
        fn("Plug-in, one asset, one period", "plugin_utility", [0.01], [[0.0025]], 1, 1, expected=(0.04 - 1) / 2, **T),
        fn("Breakeven, one asset: 1/N is the asset itself", "breakeven_obs", [0.01], [[0.0025]], expected=None),
        fn("Breakeven, means proportional to S 1", "breakeven_obs", [0.02, 0.045], [[0.04, 0], [0, 0.09]], expected=None),
        fn("Plug-in, zero means: pure loss", "plugin_utility", [0.0, 0.0, 0.0], [[0.04, 0.01, 0.0], [0.01, 0.09, 0.0], [0.0, 0.0, 0.01]], 3, 60,
           expected=-3 / 60 / 6, **T),
        fn("Not positive definite", "plugin_utility", MU, [[0.0025, 0.0025], [0.0025, 0.0025]], 2, 100, expected=None),
        fn("Breakeven, a hedge pair", "breakeven_obs", [0.01, 0.002], [[0.0025, 0.0018], [0.0018, 0.0016]], **T),
    ]
    t += [
        fn("Plug-in, six assets, five years of months", "plugin_utility", MU6, C6, 3, 60, hidden=True, **T),
        fn("Equal weights, six assets", "equal_weight_utility", MU6, C6, 3, hidden=True, **T),
        fn("Breakeven, six assets", "breakeven_obs", MU6, C6, hidden=True),
        fn("Breakeven, eight assets", "breakeven_obs", MU8, C8, hidden=True),
        fn("Plug-in, eight assets, ten million periods", "plugin_utility", MU8, C8, 5, 10 ** 7, hidden=True, **T),
        fn("Equal weights, means summing to zero", "equal_weight_utility", [0.01, -0.01], C, 2, hidden=True, expected=0.0, **T),
    ]
    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: two assets, 100 periods", "shrunk_plugin", MU, C, 2, 100,
           expected=[TH2 / (TH2 + 0.02), TH2 ** 2 / (TH2 + 0.02) / 4], **F, **T),
        fn("Follow-up: zero means", "shrunk_plugin", [0.0, 0.0], C, 2, 100, expected=[0.0, 0.0], **F, **T),
        fn("Follow-up: lots of data, almost no shrinkage", "shrunk_plugin", MU, C, 2, 10 ** 7, **F, **T),
        fn("Follow-up: six assets, one year", "shrunk_plugin", MU6, C6, 3, 12, hidden=True, **F, **T),
        fn("Follow-up: not positive definite", "shrunk_plugin", MU, [[0.0025, 0.0025], [0.0025, 0.0025]], 2, 100, expected=None, **F),
    ]
    return t
