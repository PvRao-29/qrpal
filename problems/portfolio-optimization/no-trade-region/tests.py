import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
B = (0.05, 0.2, 2.5)


def tests():
    rng = random.Random(9708)
    t = [
        fn("Band, symmetric costs", "no_trade_band", *B, 0.002, 0.002, expected=[0.48, 0.52], **T),
        fn("Band, no costs: a point", "no_trade_band", *B, 0.0, 0.0, expected=[0.5, 0.5], **T),
        fn("Band, selling costs more", "no_trade_band", *B, 0.001, 0.004, expected=[0.49, 0.54], **T),
        fn("Band, negative expected return", "no_trade_band", -0.03, 0.3, 4.0, 0.003, 0.001, **T),
        fn("Buy to the edge", "rebalance", 0.0, *B, 0.002, 0.002, 0.0, expected=0.48, **T),
        fn("Impact: part of the way", "rebalance", 0.0, *B, 0.002, 0.002, 0.1, expected=0.24, **T),
        fn("Inside the band: stay", "rebalance", 0.5, *B, 0.002, 0.002, 0.0, expected=0.5, **T),
        fn("On the edge: stay", "rebalance", 0.52, *B, 0.002, 0.002, 0.3, expected=0.52, **T),
        fn("Sell down from a leveraged position", "rebalance", 1.5, *B, 0.002, 0.003, 0.0, expected=0.53, **T),
        fn("Sell with impact", "rebalance", 1.5, *B, 0.002, 0.003, 0.05, **T),
        fn("No costs at all: go to the target", "rebalance", -0.7, *B, 0.0, 0.0, 0.0, expected=0.5, **T),
        fn("Only impact: partial adjustment to the target", "rebalance", 0.0, *B, 0.0, 0.0, 0.1, expected=0.25, **T),
    ]
    for i in range(4):
        mu, sig, g = round(rng.uniform(-0.1, 0.1), 4), round(rng.uniform(0.05, 0.5), 3), round(rng.uniform(0.5, 10), 2)
        cb, cs, k = round(rng.uniform(0, 0.01), 5), round(rng.uniform(0, 0.01), 5), rng.choice([0.0, round(rng.uniform(0, 0.5), 3)])
        x = round(rng.uniform(-3, 3), 3)
        t.append(fn(f"Random case {i + 1}", "rebalance", x, mu, sig, g, cb, cs, k, hidden=True, **T))
    t.append(fn("Tiny volatility: a wide band", "no_trade_band", 0.001, 0.001, 1.0, 1e-5, 2e-5, hidden=True, **T))
    t.append(fn("Huge impact: barely trade", "rebalance", 0.0, *B, 0.002, 0.002, 1e6, hidden=True, **T))
    F = {"tag": "Follow-up"}
    mus = [round(0.05 + 0.03 * rng.gauss(0, 1), 5) for _ in range(500)]
    t += [
        fn("Follow-up: four forecasts", "rebalance_path", 0.0, [0.05, 0.06, 0.04, 0.05], 0.2, 2.5, 0.002, 0.002, 0.0,
           expected={"positions": [0.48, 0.58, 0.42, 0.48], "turnover": 0.8, "cost": 0.0016}, **F, **T),
        fn("Follow-up: no forecasts", "rebalance_path", 0.3, [], 0.2, 2.5, 0.002, 0.002, 0.0,
           expected={"positions": [], "turnover": 0.0, "cost": 0.0}, **F, **T),
        fn("Follow-up: forecasts inside the band", "rebalance_path", 0.5, [0.0505, 0.0495, 0.051], 0.2, 2.5, 0.002, 0.002, 0.1,
           expected={"positions": [0.5, 0.5, 0.5], "turnover": 0.0, "cost": 0.0}, **F, **T),
        fn("Follow-up: with impact", "rebalance_path", 0.0, [0.05, 0.06, 0.04, 0.05], 0.2, 2.5, 0.002, 0.002, 0.1, **F, **T),
        fn("Follow-up: 500 noisy forecasts", "rebalance_path", 0.0, mus, 0.2, 2.5, 0.002, 0.003, 0.05, hidden=True, **F, **T),
        fn("Follow-up: 500 noisy forecasts, no impact", "rebalance_path", 0.0, mus, 0.2, 2.5, 0.004, 0.004, 0.0, hidden=True, **F, **T),
    ]
    return t
