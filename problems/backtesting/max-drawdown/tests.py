import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up"}


def _returns(rng, n, mu, sd):
    return [round(max(-0.9, rng.gauss(mu, sd)), 4) + 0.0 for _ in range(n)]      # + 0.0 turns -0.0 into 0.0


def tests():
    rng = random.Random(23)
    t = [
        # equity 1.1, 0.88, 0.924, 0.8316, 1.08108  ->  1 - 0.8316 / 1.1
        fn("Statement example", "max_drawdown", [0.10, -0.20, 0.05, -0.10, 0.30], expected=0.244, **T),
        fn("Losses from the start", "max_drawdown", [-0.1, -0.1], expected=0.19, **T),
        fn("Only gains", "max_drawdown", [0.01, 0.02, 0.0, 0.03], expected=0.0, **T),
        fn("Empty", "max_drawdown", [], expected=0.0, **T),
        # equity 1.1, 0.66, 1.32, 1.056: the deepest fall (0.4) is not from the global maximum
        fn("Deepest fall is before the global peak", "max_drawdown", [0.1, -0.4, 1.0, -0.2], expected=0.4, **T),
        # the same four returns in two orders: same final equity 0.924, different drawdown
        fn("Order matters: gains first", "max_drawdown", [0.5, -0.2, 0.1, -0.3], expected=0.384, **T),
        fn("Order matters: losses first", "max_drawdown", [-0.2, -0.3, 0.5, 0.1], expected=0.44, **T),
    ]
    for i, (n, mu, sd) in enumerate([(60, 0.004, 0.04), (500, 0.0005, 0.012), (2000, -0.0002, 0.02)]):
        t.append(fn(f"Random returns #{i + 1}", "max_drawdown", _returns(rng, n, mu, sd), hidden=True, **T))
    t.append(fn("Long track record (needs one pass)", "max_drawdown", _returns(rng, 200000, 0.0003, 0.01),
                hidden=True, **T))

    t += [
        fn("Follow-up: under water in the statement example", "longest_underwater", [0.10, -0.20, 0.05, -0.10, 0.30],
           expected=4, **F),
        fn("Follow-up: an exact recovery ends the spell", "longest_underwater", [-0.5, 1.0], expected=1, **F),
        # equity 1.1, 1.045, 1.0659, 1.17249, 0.937992: under water in periods 2-3 and 5
        fn("Follow-up: two spells", "longest_underwater", [0.1, -0.05, 0.02, 0.1, -0.2], expected=2, **F),
        fn("Follow-up: flat periods", "longest_underwater", [0.1, 0.0, 0.0, -0.1, 0.0, 0.0, 0.2], expected=3, **F),
        fn("Follow-up: never under water", "longest_underwater", [0.01, 0.0, 0.02], expected=0, **F),
        fn("Follow-up: PnL drawdown", "drawdown_pnl", [5, -3, -4, 6, 2, -1], expected=7.0, rtol=1e-9, **F),
        fn("Follow-up: PnL below the starting zero", "drawdown_pnl", [-2, -3, 1], expected=5.0, rtol=1e-9, **F),
        fn("Follow-up: empty PnL", "drawdown_pnl", [], expected=0.0, rtol=1e-9, **F),
    ]
    for i, (n, mu, sd) in enumerate([(300, 0.001, 0.02), (5000, 0.0002, 0.01)]):
        t.append(fn(f"Follow-up: random time under water #{i + 1}", "longest_underwater", _returns(rng, n, mu, sd),
                    hidden=True, **F))
    t.append(fn("Follow-up: long time under water (needs one pass)", "longest_underwater",
                _returns(rng, 100000, 0.0002, 0.01), hidden=True, **F))
    for i, n in enumerate([200, 4000]):
        pnl = [round(rng.gauss(15.0, 400.0), 2) + 0.0 for _ in range(n)]
        t.append(fn(f"Follow-up: random PnL #{i + 1}", "drawdown_pnl", pnl, hidden=True, rtol=1e-9, **F))
    return t


def scale(n):
    rng = random.Random(n)
    return fn(f"n={n}", "max_drawdown", _returns(rng, n, 0.0003, 0.01))


SCALE = {"sizes": [4000, 8000, 16000, 32000, 64000, 128000], "label": "n = len(returns)", "per_op": False}
