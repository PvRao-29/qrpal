import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up"}


def _returns(rng, n, mu, sd):
    return [round(max(-0.9, rng.gauss(mu, sd)), 4) + 0.0 for _ in range(n)]      # + 0.0 turns -0.0 into 0.0


def tests():
    rng = random.Random(101)
    ex = [0.10, -0.20, 0.05, -0.10, 0.30]
    t = [
        fn("Statement example: the curve", "equity_curve", ex, expected=[1.1, 0.88, 0.924, 0.8316, 1.08108], **T),
        fn("Statement example: total return", "total_return", ex, expected=0.08108, **T),
        # 1.08108^(1/5) - 1
        fn("Statement example: five yearly returns", "cagr", ex, 1, expected=0.015714299460969215, **T),
        fn("Up 50% then down 50% is not flat", "total_return", [0.5, -0.5], expected=-0.25, **T),
        fn("Doubling then halving is flat", "equity_curve", [1.0, -0.5], expected=[2.0, 1.0], **T),
        fn("Empty curve", "equity_curve", [], expected=[]),
        fn("Empty total return", "total_return", [], expected=0.0, **T),
        fn("A wipe-out stays at zero", "equity_curve", [0.5, -1.0, 0.2], expected=[1.5, 0.0, 0.0], **T),
        # 1.01^12 - 1
        fn("Twelve months at 1%", "cagr", [0.01] * 12, 12, expected=0.12682503013196977, **T),
        fn("One two-year period", "cagr", [0.21], 0.5, expected=0.1, **T),
        fn("Six months of a monthly record", "cagr", [0.02, -0.01, 0.03, 0.0, 0.01, 0.01], 12, **T),
        # sqrt(0.75) - 1
        fn("Two years: +50%, -50%", "cagr", [0.5, -0.5], 1, expected=-0.1339745962155614, **T),
        fn("Wiped out", "cagr", [0.5, -1.0, 0.2], 12, expected=None),
        fn("Worse than wiped out", "cagr", [0.1, -1.5, -1.5], 4, expected=None),
        fn("No returns, no growth rate", "cagr", [], 252, expected=None),
    ]
    for i, (n, p, mu, sd) in enumerate([(36, 12, 0.008, 0.04), (252, 252, 0.0005, 0.012), (10, 4, -0.01, 0.08)]):
        t.append(fn(f"Random curve #{i + 1}", "equity_curve", _returns(rng, n, mu, sd), hidden=True, **T))
    for i, (n, p, mu, sd) in enumerate([(60, 12, 0.006, 0.05), (500, 252, 0.0004, 0.01)]):
        t.append(fn(f"Random total return #{i + 1}", "total_return", _returns(rng, n, mu, sd), hidden=True, **T))
    for i, (n, p, mu, sd) in enumerate([(30, 12, 0.01, 0.05), (756, 252, 0.0006, 0.011), (7, 0.25, 0.3, 0.4),
                                        (90, 52, -0.002, 0.03)]):
        t.append(fn(f"Random CAGR #{i + 1}", "cagr", _returns(rng, n, mu, sd), p, hidden=True, **T))
    t.append(fn("Hidden wipe-out", "cagr", [0.02, 0.03, -1.0], 12, expected=None, hidden=True))

    t += [
        fn("Follow-up: statement example", "pnl_from_positions", [10, 10, -5], [100, 102, 101, 99],
           expected=[20, -10, 10], rtol=1e-9, **F),
        fn("Follow-up: flat periods earn nothing", "pnl_from_positions", [0, 3, 0], [50.0, 51.5, 49.0, 60.0],
           expected=[0.0, -7.5, 0.0], rtol=1e-9, **F),
        fn("Follow-up: a short gains when the price falls", "pnl_from_positions", [-2, -2], [10.0, 9.0, 9.5],
           expected=[2.0, -1.0], rtol=1e-9, **F),
        fn("Follow-up: no positions", "pnl_from_positions", [], [100.0], expected=[], **F),
    ]
    for i, n in enumerate([40, 400]):
        prices = [100.0]
        for _ in range(n):
            prices.append(round(prices[-1] * (1 + rng.gauss(0.0, 0.01)), 2))
        pos = [rng.randint(-20, 20) for _ in range(n)]
        t.append(fn(f"Follow-up: random positions #{i + 1}", "pnl_from_positions", pos, prices, hidden=True,
                    rtol=1e-9, atol=1e-9, **F))
    return t
