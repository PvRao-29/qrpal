import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}
FU = {"tag": "Follow-up"}

P3 = [[0.7, 0.3, 0.0], [0.2, 0.6, 0.2], [0.0, 0.3, 0.7]]
A3 = [-1.0, 0.0, 1.0]


def ar1_chain(rng, S, phi):
    """A discretised AR(1) signal on S equally spaced states: row s puts weight on states near phi * (its level),
    rounded to 3 decimals with the last entry fixed so the row sums to exactly 1 (in decimal)."""
    levels = [-1 + 2 * i / (S - 1) for i in range(S)]
    rows = []
    for x in levels:
        w = [math.exp(-((y - phi * x) ** 2) / (2 * 0.15)) for y in levels]
        tot = sum(w)
        r = [round(v / tot, 3) for v in w]
        r[-1] = round(1 - sum(r[:-1]), 3)
        rows.append(r)
    alphas = [round(0.8 * x + rng.uniform(-0.02, 0.02), 3) for x in levels]
    return rows, alphas


def tests():
    rng = random.Random(9522)
    c5, c7, c7b = ar1_chain(rng, 5, 0.8), ar1_chain(rng, 7, 0.95), ar1_chain(rng, 7, 0.5)
    return [
        fn("One period, one state: band by hand", "no_trade_bands", [[1]], [1], 0.1, 0.3, 10, 1, expected=[[3, 7]]),
        fn("One period: value from flat", "optimal_value", [[1]], [1], 0.1, 0.3, 10, 1, 0, 0, expected=1.2, **T),
        fn("Free trading: the band is the target", "no_trade_bands", [[1]], [1], 0.1, 0.0, 10, 1, expected=[[5, 5]]),
        fn("Position limit cuts the band", "no_trade_bands", [[1]], [1], 0.1, 0.3, 2, 1, expected=[[2, 2]]),
        fn("No alpha: stay flat-ish", "no_trade_bands", [[1]], [0], 0.5, 0.2, 5, 3, expected=[[0, 0]]),
        fn("Three states, one period", "no_trade_bands", P3, A3, 0.1, 0.3, 10, 1, expected=[[-7, -3], [-2, 2], [3, 7]]),
        fn("Three states, ten periods", "no_trade_bands", P3, A3, 0.1, 0.3, 10, 10),
        fn("Three states, ten periods: value", "optimal_value", P3, A3, 0.1, 0.3, 10, 10, 1, 0, **T),
        fn("Five-state AR(1) signal", "no_trade_bands", *c5, 0.05, 0.5, 12, 15),
        fn("Five-state AR(1) signal: value", "optimal_value", *c5, 0.05, 0.5, 12, 15, 4, -3, **T),
        fn("Persistent signal, seven states, hidden", "no_trade_bands", *c7, 0.04, 0.8, 15, 20, hidden=True),
        fn("Persistent signal: value, hidden", "optimal_value", *c7, 0.04, 0.8, 15, 20, 0, 10, hidden=True, **T),
        fn("Fast signal, seven states, hidden", "no_trade_bands", *c7b, 0.04, 0.8, 15, 20, hidden=True),
        fn("Fast signal, expensive trading, hidden", "no_trade_bands", *c7b, 0.04, 2.5, 15, 20, hidden=True),
        fn("Fast signal: value from the wrong side, hidden", "optimal_value", *c7b, 0.04, 2.5, 15, 20, 5, -4, hidden=True, **T),
    ]
