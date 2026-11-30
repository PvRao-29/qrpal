import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up"}

SIG = [0.5, -1.0, 0.0, 2.0]
RET = [0.01, 0.02, -0.03, 0.04]
# a mean-reverting return series, and a "signal" that is just today's return
LEAK = [0.01, -0.02, 0.015, -0.01, 0.02, -0.015, 0.01, -0.005]


def _rets(rng, n, sd=0.01):
    return [round(rng.gauss(0.0, sd), 4) + 0.0 for _ in range(n)]


def _trailing_mean(xs, w):
    """Mean of the last w values up to and including today: a signal that leaks under lag 0."""
    return [round(sum(xs[max(0, t - w + 1):t + 1]) / (t + 1 - max(0, t - w + 1)), 6) + 0.0 for t in range(len(xs))]


def tests():
    rng = random.Random(47)
    t = [
        fn("Statement example, lag 1", "strategy_returns", SIG, RET, 1, 0.001, expected=[0.0, 0.019, 0.028, -0.001], **T),
        fn("Statement example, lag 0", "strategy_returns", SIG, RET, 0, 0.001,
           expected=[0.009, -0.022, -0.001, 0.039], **T),
        fn("Signal is today's return, lag 0: never loses", "strategy_returns", LEAK, LEAK, 0, 0.0,
           expected=[0.01, 0.02, 0.015, 0.01, 0.02, 0.015, 0.01, 0.005], **T),
        fn("Same signal, lag 1: loses every period", "strategy_returns", LEAK, LEAK, 1, 0.0,
           expected=[0.0, -0.02, -0.015, -0.01, -0.02, -0.015, -0.01, -0.005], **T),
        fn("Zero signal means flat", "strategy_returns", [1.0, 0.0, -2.0, -0.5, 0.0], [0.02, 0.05, 0.01, -0.03, 0.04],
           0, 0.002, expected=[0.018, -0.002, -0.012, 0.03, -0.002], **T),
        fn("Lag longer than the data", "strategy_returns", [1.0, -1.0, 1.0], [0.01, 0.02, 0.03], 5, 0.001,
           expected=[0.0, 0.0, 0.0], **T),
        fn("Empty", "strategy_returns", [], [], 1, 0.001, expected=[]),
    ]
    for i, (n, w, lag, cost) in enumerate([(60, 3, 0, 0.001), (60, 3, 1, 0.0005), (250, 5, 2, 0.001)]):
        r = _rets(rng, n)
        t.append(fn(f"Trailing-mean signal #{i + 1}", "strategy_returns", _trailing_mean(r, w), r, lag, cost,
                    hidden=True, **T))
    for i, (n, lag, cost) in enumerate([(80, 1, 0.002), (400, 3, 0.0003)]):
        sig = [round(rng.gauss(0.0, 1.0), 1) + 0.0 for _ in range(n)]          # one decimal: exact zeros do occur
        t.append(fn(f"Random signal with flat periods #{i + 1}", "strategy_returns", sig, _rets(rng, n), lag, cost,
                    hidden=True, **T))

    t += [
        fn("Follow-up: turnover, statement example", "turnover", SIG, 1, expected=1.0, rtol=1e-9, **F),
        fn("Follow-up: flipping every period", "turnover", [1.0, -1.0, 1.0, -1.0], 0, expected=1.75, rtol=1e-9, **F),
        fn("Follow-up: break-even, statement example", "breakeven_cost", SIG, RET, 1, expected=0.0125, rtol=1e-9, **F),
        fn("Follow-up: break-even with look-ahead", "breakeven_cost", LEAK, LEAK, 0, expected=0.105 / 15, rtol=1e-9, **F),
        fn("Follow-up: break-even with the honest lag is negative", "breakeven_cost", LEAK, LEAK, 1,
           expected=-0.095 / 13, rtol=1e-9, **F),
        fn("Follow-up: never trades", "breakeven_cost", [0.0, 0.0, 0.0], [0.01, -0.02, 0.01], 0, expected=None, **F),
    ]
    for i, (n, w, lag) in enumerate([(120, 4, 0), (120, 4, 1)]):
        r = _rets(rng, n)
        sig = _trailing_mean(r, w)
        t.append(fn(f"Follow-up: random turnover #{i + 1}", "turnover", sig, lag, hidden=True, rtol=1e-9, **F))
        t.append(fn(f"Follow-up: random break-even #{i + 1}", "breakeven_cost", sig, r, lag, hidden=True, rtol=1e-9, **F))
    return t
