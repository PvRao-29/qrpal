import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}

EX = [0.01, -0.01, 0.03, 0.03, 0.01, 0.012, 0.02]
# 18 daily returns: quiet, with two isolated 5% shocks (periods 7 and 14)
SHOCKS = [0.004, -0.006, 0.005, -0.003, 0.006, -0.004, 0.003, -0.05, 0.004, -0.005, 0.006, -0.003, 0.004, -0.006,
          0.05, -0.004, 0.005, -0.003]
# a quiet regime followed by a wild one that persists
REGIMES = [0.004, -0.005, 0.006, -0.004, 0.005, -0.006, 0.02, -0.03, 0.025, -0.02, 0.03, -0.025, 0.02, -0.03]


def _sd(xs):
    m = sum(xs) / len(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def _scaled(returns, window, target, ppy, cap, lookahead):
    """Inputs for the two realised_vol tests: the scaled series with the honest window (returns before t) and with
    the window that ends at t (look-ahead), rounded to 6 decimals so the lists are readable."""
    out = []
    for t in range(len(returns)):
        w = returns[t - window + 1:t + 1] if lookahead else returns[t - window:t]
        if t < window or min(w) == max(w):
            out.append(None)
        else:
            out.append(round(min(cap, target / (_sd(w) * math.sqrt(ppy))) * returns[t], 6))
    return out


def _series(rng, n, sd_lo, sd_hi, p_switch):
    out, sd = [], sd_lo
    for _ in range(n):
        if rng.random() < p_switch:
            sd = sd_hi if sd == sd_lo else sd_lo
        out.append(round(rng.gauss(0.0004, sd), 4) + 0.0)
    return out


def tests():
    rng = random.Random(404)
    t = [
        fn("Statement example", "vol_target_weights", EX, 2, 0.10, 50, 2.0,
           expected=[None, None, 1.0, 0.5, None, 1.0, 2.0], **T),
        fn("Not enough history", "vol_target_weights", [0.01, -0.02, 0.03], 3, 0.10, 252, 2.0,
           expected=[None, None, None], **T),
        fn("No returns", "vol_target_weights", [], 5, 0.10, 252, 2.0, expected=[]),
        # window of 2 with P = 50: vol = 5 |a - b| = 0.05, 0.15, 0.25  ->  0.2 / vol = 4, 4/3, 0.8, cap 1.5
        fn("The cap binds when the market is quiet", "vol_target_weights", [0.0, 0.01, -0.02, 0.03, 0.0], 2, 0.2, 50,
           1.5, expected=[None, None, 1.5, 4 / 3, 0.8], **T),
        # t = 5: window 0.1, 0.1, 0.2 has s^2 = 1/300, annual vol sqrt(12 / 300) = 0.2
        fn("A window with no variation (watch the round-off)", "vol_target_weights", [0.1, 0.1, 0.1, 0.1, 0.2, 0.1], 3,
           0.15, 12, 3.0, expected=[None, None, None, None, None, 0.75], **T),
        fn("Two shocks", "vol_target_weights", SHOCKS, 4, 0.10, 252, 3.0, **T),
        fn("Quiet regime, then a wild one", "vol_target_weights", REGIMES, 4, 0.10, 252, 3.0, **T),
    ]
    for i, (n, win, tgt, ppy, cap) in enumerate([(40, 5, 0.10, 252, 2.0), (120, 20, 0.15, 252, 4.0),
                                                 (60, 6, 0.08, 12, 1.0), (300, 60, 0.12, 252, 2.5)]):
        t.append(fn(f"Random series #{i + 1}", "vol_target_weights", _series(rng, n, 0.006, 0.02, 0.05), win, tgt,
                    ppy, cap, hidden=True, **T))
    flat = [0.0] * 6 + _series(rng, 30, 0.01, 0.03, 0.1) + [0.01] * 5 + _series(rng, 10, 0.01, 0.03, 0.1)
    t.append(fn("Flat stretches inside a longer record", "vol_target_weights", flat, 4, 0.10, 252, 2.0, hidden=True,
                **T))
    t.append(fn("Eight years of daily returns", "vol_target_weights", _series(rng, 2000, 0.007, 0.02, 0.02), 60, 0.10,
                252, 3.0, hidden=True, **T))

    honest = _scaled(SHOCKS, 4, 0.10, 252, 3.0, False)
    peeking = _scaled(SHOCKS, 4, 0.10, 252, 3.0, True)
    t += [
        fn("Follow-up: statement example, scaled", "scaled_returns", EX, 2, 0.10, 50, 2.0,
           expected=[None, None, 0.03, 0.015, None, 0.012, 0.04], **F),
        # mean 0.02425, squared deviations sum to 0.00051675, / 3, sqrt, * sqrt(50)
        fn("Follow-up: statement example, realised vol", "realised_vol", [None, None, 0.03, 0.015, None, 0.012, 0.04],
           50, expected=math.sqrt(0.00051675 / 3 * 50), **F),
        fn("Follow-up: two shocks, scaled", "scaled_returns", SHOCKS, 4, 0.10, 252, 3.0, **F),
        fn("Follow-up: quiet then wild, scaled", "scaled_returns", REGIMES, 4, 0.10, 252, 3.0, **F),
        fn("Follow-up: one usable entry is not enough", "realised_vol", [None, None, 0.02], 252, expected=None,
           tag="Follow-up"),
        fn("Follow-up: nothing usable", "realised_vol", [None, None], 12, expected=None, tag="Follow-up"),
        fn("Follow-up: None entries are skipped, not zeros", "realised_vol", [None, 0.01, None, 0.03, None], 8,
           expected=0.04, **F),
        fn("Follow-up: two shocks, honest window (target was 0.10)", "realised_vol", honest, 252, **F),
        fn("Follow-up: two shocks, window ending at t (look-ahead: smoother, and not tradable)", "realised_vol",
           peeking, 252, **F),
    ]
    for i, (n, win, tgt, ppy, cap) in enumerate([(50, 5, 0.10, 252, 2.0), (250, 20, 0.15, 252, 3.0),
                                                 (48, 6, 0.10, 12, 1.5)]):
        t.append(fn(f"Follow-up: random scaled series #{i + 1}", "scaled_returns", _series(rng, n, 0.006, 0.02, 0.05),
                    win, tgt, ppy, cap, hidden=True, **F))
    for i, (n, win, tgt, ppy, cap) in enumerate([(80, 10, 0.10, 252, 2.0), (500, 40, 0.12, 252, 3.0)]):
        sc = _scaled(_series(rng, n, 0.006, 0.02, 0.05), win, tgt, ppy, cap, False)
        t.append(fn(f"Follow-up: random realised vol #{i + 1}", "realised_vol", sc, ppy, hidden=True, **F))
    return t
