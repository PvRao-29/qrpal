import math
import random
from engine.spec import fn

V = {"rtol": 1e-8, "atol": 0.0}
F = {"tag": "Follow-up"}


def _N(x):
    return 0.5 * math.erfc(-x / math.sqrt(2))


def _bs(S, K, T, r, q, v, kind):
    sd = v * math.sqrt(T)
    d1 = (math.log(S / K) + (r - q + v * v / 2) * T) / sd
    c = S * math.exp(-q * T) * _N(d1) - K * math.exp(-r * T) * _N(d1 - sd)
    if kind == "call":
        return c
    return K * math.exp(-r * T) * _N(-(d1 - sd)) - S * math.exp(-q * T) * _N(-d1)


def _bach(F, K, T, r, s, kind):
    sd = s * math.sqrt(T)
    d = (F - K) / sd
    n = math.exp(-d * d / 2) / math.sqrt(2 * math.pi)
    v = (F - K) * _N(d) + sd * n if kind == "call" else (K - F) * _N(-d) + sd * n
    return math.exp(-r * T) * v


def tests():
    rng = random.Random(1010)
    t = [
        fn("The textbook call back to 20%", "implied_vol", 10.450583572185565, 100, 100, 1, 0.05, 0, "call",
           expected=0.2, **V),
        fn("The textbook put back to 20%", "implied_vol", 5.573526022256971, 100, 100, 1, 0.05, 0, "put",
           expected=0.2, **V),
        fn("A price of 1e-117 in the far wing", "implied_vol", 1.754857377800764e-117, 100, 1000, 1, 0, 0, "call",
           expected=0.1, **V),
        fn("Below intrinsic: no vol", "implied_vol", 19.0, 100, 80, 1, 0, 0, "call", expected=None),
        fn("Exactly intrinsic: no vol", "implied_vol", 20.0, 100, 80, 1, 0, 0, "call", expected=None),
        fn("Worth the whole stock: no vol", "implied_vol", 100.0, 100, 80, 1, 0, 0, "call", expected=None),
        fn("Zero price: no vol", "implied_vol", 0.0, 100, 120, 0.5, 0.02, 0, "call", expected=None),
        fn("Put above the discounted strike: no vol", "implied_vol", 99.0, 100, 100, 1, 0.05, 0, "put", expected=None),
        fn("Deep in the money call (parity first)", "implied_vol", _bs(100, 60, 1, 0.05, 0.01, 0.3, "call"),
           100, 60, 1, 0.05, 0.01, "call", **V),
        fn("Short-dated out of the money put", "implied_vol", _bs(100, 95, 7 / 365, 0.03, 0, 0.25, "put"),
           100, 95, 7 / 365, 0.03, 0, "put", **V),
        fn("Very high vol", "implied_vol", _bs(50, 50, 2, 0.02, 0, 3.0, "call"), 50, 50, 2, 0.02, 0, "call", **V),
        fn("Very low vol near the money", "implied_vol", _bs(100, 101, 0.25, 0.0, 0, 0.01, "call"),
           100, 101, 0.25, 0.0, 0, "call", **V),
        fn("A wing put worth 1e-40", "implied_vol", 1e-40, 100, 40, 0.5, 0.01, 0, "put", **V),
    ]
    for i in range(5):
        S = round(rng.uniform(20, 200), 2)
        K = round(S * math.exp(rng.uniform(-0.8, 0.8)), 2)
        Tm, r, q, v = round(rng.uniform(0.02, 4), 3), round(rng.uniform(-0.01, 0.08), 4), round(rng.uniform(0, 0.04), 4), round(rng.uniform(0.05, 1.5), 3)
        kind = rng.choice(["call", "put"])
        t.append(fn(f"Random price #{i + 1}", "implied_vol", _bs(S, K, Tm, r, q, v, kind), S, K, Tm, r, q, kind,
                    hidden=True, **V))
    t.append(fn("Above the upper bound, hidden", "implied_vol", 120.0, 100, 50, 1, 0.0, 0.0, "call", hidden=True,
                expected=None))
    t += [
        fn("Follow-up: Bachelier at the money", "implied_normal_vol", 10 / math.sqrt(2 * math.pi), 100, 100, 1, 0, "call",
           expected=10.0, **F, **V),
        fn("Follow-up: negative forward", "implied_normal_vol", _bach(-0.5, 0.25, 2, 0.01, 0.8, "put"), -0.5, 0.25, 2, 0.01,
           "put", expected=0.8, **F, **V),
        fn("Follow-up: below intrinsic", "implied_normal_vol", 0.9, 1.0, 0.0, 1, 0.0, "call", expected=None, **F),
        fn("Follow-up: rate cap", "implied_normal_vol", _bach(0.025, 0.03, 1, 0.025, 0.008, "call"), 0.025, 0.03, 1,
           0.025, "call", **F, **V),
        fn("Follow-up: far wing", "implied_normal_vol", 1e-30, 0.0, 2.0, 0.5, 0.0, "call", **F, **V),
    ]
    for i in range(3):
        s = rng.uniform(0.05, 5)
        Fw = round(rng.uniform(-5, 5), 3)
        K = round(Fw + rng.uniform(-3, 3) * s, 3)
        kind = rng.choice(["call", "put"])
        r = round(rng.uniform(0, 0.05), 4)
        t.append(fn(f"Follow-up: random #{i + 1}", "implied_normal_vol", _bach(Fw, K, 1.5, r, s, kind), Fw, K, 1.5, r,
                    kind, hidden=True, **F, **V))
    return t
