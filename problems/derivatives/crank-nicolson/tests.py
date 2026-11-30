import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-10}
F = {"tag": "Follow-up"}


def _bs(S, K, Tm, r, q, v, kind):
    N = lambda x: 0.5 * math.erfc(-x / math.sqrt(2))
    sd = v * math.sqrt(Tm)
    d1 = (math.log(S / K) + (r - q + v * v / 2) * Tm) / sd
    c = S * math.exp(-q * Tm) * N(d1) - K * math.exp(-r * Tm) * N(d1 - sd)
    return c if kind == "call" else c - S * math.exp(-q * Tm) + K * math.exp(-r * Tm)


def tests():
    rng = random.Random(2323)
    t = [
        fn("Textbook call on a fine grid vs Black-Scholes", "cn_price", 100, 100, 1, 0.05, 0, 0.2, "call", 400, 400, 400,
           expected=10.450583572185565, rtol=5e-4),
        fn("Finer still: the error falls by four", "cn_price", 100, 100, 1, 0.05, 0, 0.2, "call", 400, 800, 800,
           expected=10.450583572185565, rtol=1.5e-4),
        fn("Put with dividends vs Black-Scholes", "cn_price", 100, 95, 0.5, 0.03, 0.02, 0.3, "put", 400, 400, 400,
           expected=_bs(100, 95, 0.5, 0.03, 0.02, 0.3, "put"), rtol=1e-3),
        fn("Textbook call, coarse grid, exactly", "cn_price", 100, 100, 1, 0.05, 0, 0.2, "call", 300, 100, 100, **T),
        fn("Put with dividends, exactly", "cn_price", 100, 100, 1, 0.05, 0.02, 0.3, "put", 400, 120, 150, **T),
        fn("Spot between nodes", "cn_price", 101.3, 100, 1, 0.05, 0, 0.2, "call", 300, 200, 100, **T),
        fn("Out of the money, short dated", "cn_price", 100, 120, 0.25, 0.02, 0, 0.25, "call", 360, 180, 50, **T),
        fn("Deep in the money put, high rate", "cn_price", 60, 100, 2, 0.1, 0, 0.3, "put", 300, 150, 100, **T),
    ]
    for i in range(3):
        S = round(rng.uniform(50, 150), 2)
        t.append(fn(f"Random grid #{i + 1}", "cn_price", S, round(S * rng.uniform(0.8, 1.25), 2), round(rng.uniform(0.1, 2), 3),
                    round(rng.uniform(0, 0.08), 4), round(rng.uniform(0, 0.03), 4), round(rng.uniform(0.15, 0.5), 3),
                    rng.choice(["call", "put"]), round(S * 4, 2), rng.choice([80, 160, 240]), rng.choice([60, 200]),
                    hidden=True, **T))
    t += [
        fn("Follow-up: theta = 1/2 is Crank-Nicolson", "theta_scheme_price", 100, 100, 1, 0.05, 0, 0.2, "call", 300, 100,
           100, 0.5, **F, **T),
        fn("Follow-up: fully implicit", "theta_scheme_price", 100, 100, 1, 0.05, 0, 0.2, "call", 300, 200, 200, 1.0, **F, **T),
        fn("Follow-up: explicit on a stable grid", "theta_scheme_price", 100, 100, 1, 0.05, 0, 0.2, "call", 300, 60, 200,
           0.0, **F, **T),
        fn("Follow-up: hidden, theta = 0.75", "theta_scheme_price", 80, 85, 0.75, 0.04, 0.01, 0.35, "put", 320, 160, 120,
           0.75, hidden=True, **F, **T),
    ]
    return t
