import math
import random
from engine.spec import fn

P = {"rtol": 1e-7, "atol": 1e-8}
CF = {"rtol": 1e-9, "atol": 1e-12}
P2 = {"tag": "Part 2"}
F = {"tag": "Follow-up"}


def _bs_tv(S, K, T, r, q, w):
    """Black-Scholes call with total variance w."""
    N = lambda x: 0.5 * math.erfc(-x / math.sqrt(2))
    sd = math.sqrt(w)
    d1 = (math.log(S / K) + (r - q) * T) / sd + sd / 2
    return S * math.exp(-q * T) * N(d1) - K * math.exp(-r * T) * N(d1 - sd)


def tests():
    rng = random.Random(2525)
    # vanishing vol of vol: Black-Scholes with the expected average variance
    w = 0.04 + (0.09 - 0.04) * (1 - math.exp(-3.0)) / 3.0
    LT = (0.04, 0.5, 0.04, 1.0, -0.9)                     # long-dated, high vol of vol, strong skew
    t = [
        fn("No vol of vol: Black-Scholes at 20%", "heston_call", 100, 100, 1, 0.05, 0, 0.04, 2.0, 0.04, 1e-4, 0.0,
           expected=10.450583572185565, **P),
        fn("No vol of vol: the average variance", "heston_call", 100, 110, 1, 0.02, 0.01, 0.09, 3.0, 0.04, 1e-4, 0.0,
           expected=_bs_tv(100, 110, 1, 0.02, 0.01, w), **P),
        fn("Equity-like skew, at the money", "heston_call", 100, 100, 1, 0.05, 0, 0.04, 2.0, 0.04, 0.3, -0.7, **P),
        fn("Ten years, vol of vol 1, rho -0.9", "heston_call", 100, 100, 10, 0.0, 0, *LT, **P),
        fn("Deep in the money, short dated", "heston_call", 100, 60, 0.1, 0.0, 0, 0.04, 2.0, 0.04, 0.5, -0.7, **P),
        fn("Far out of the money", "heston_call", 100, 180, 0.5, 0.0, 0, 0.04, 2.0, 0.04, 0.5, -0.7, **P),
        fn("Two weeks, low variance", "heston_call", 100, 100, 0.05, 0.0, 0, 0.005, 2.0, 0.005, 0.5, -0.7, **P),
        fn("High vol of vol, dividends", "heston_call", 50, 45, 3, 0.03, 0.02, 0.09, 0.3, 0.15, 1.2, -0.5, **P),
    ]
    for i in range(4):
        S = round(rng.uniform(20, 300), 2)
        t.append(fn(f"Random Heston #{i + 1}", "heston_call", S, round(S * math.exp(rng.uniform(-0.4, 0.4)), 2),
                    round(rng.uniform(0.1, 5), 3), round(rng.uniform(0, 0.06), 4), round(rng.uniform(0, 0.03), 4),
                    round(rng.uniform(0.01, 0.2), 4), round(rng.uniform(0.3, 5), 3), round(rng.uniform(0.01, 0.2), 4),
                    round(rng.uniform(0.1, 1.2), 3), round(rng.uniform(-0.95, 0.3), 3), hidden=True, **P))
    t += [
        fn("Part 2: the characteristic function, small u", "heston_cf", 0.5, 100, 1, 0.05, 0, 0.04, 2.0, 0.04, 0.3, -0.7,
           **P2, **CF),
        fn("Part 2: long-dated, u = 5", "heston_cf", 5.0, 100, 10, 0.0, 0, *LT, **P2, **CF),
        fn("Part 2: long-dated, u = 40 (where the naive form jumps branch)", "heston_cf", 40.0, 100, 10, 0.0, 0, *LT,
           **P2, **CF),
        fn("Part 2: u = 0 is 1", "heston_cf", 0.0, 100, 2, 0.03, 0.01, 0.04, 1.0, 0.06, 0.6, -0.5,
           expected=[1.0, 0.0], **P2, **CF),
        fn("Part 2: hidden", "heston_cf", 12.5, 80, 30, 0.02, 0.0, 0.2, 0.2, 0.3, 1.5, -0.95, hidden=True, **P2, **CF),
        fn("Follow-up: put by parity", "heston_put", 100, 100, 1, 0.05, 0, 0.04, 2.0, 0.04, 0.3, -0.7, **F, **P),
        fn("Follow-up: far out of the money put", "heston_put", 100, 60, 0.5, 0.0, 0, 0.04, 2.0, 0.04, 0.5, -0.7, **F, **P),
        fn("Follow-up: hidden put", "heston_put", 100, 120, 2, 0.03, 0.0, 0.06, 1.0, 0.05, 0.8, -0.6, hidden=True, **F, **P),
    ]
    return t
