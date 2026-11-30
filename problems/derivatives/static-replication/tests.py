import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}
F = {"tag": "Follow-up"}


def _bs_call(S, K, T, r, q, v):
    sd = v * math.sqrt(T)
    d1 = (math.log(S / K) + (r - q + v * v / 2) * T) / sd
    N = lambda x: 0.5 * math.erfc(-x / math.sqrt(2))
    return S * math.exp(-q * T) * N(d1) - K * math.exp(-r * T) * N(d1 - sd)


def _payoff(rng, m):
    xs = [0.0]
    for _ in range(m):
        xs.append(round(xs[-1] + rng.uniform(1, 30), 2))
    ys = [round(rng.uniform(-50, 50), 3) for _ in range(m + 1)]
    return xs, ys, round(rng.uniform(-3, 3), 3)


def tests():
    rng = random.Random(202)
    t = [
        fn("Bull call spread", "replicate", [0, 90, 110], [0, 0, 20], 0, expected=[0.0, 0.0, [1.0, -1.0]], **T),
        fn("Straddle", "replicate", [0, 100], [100, 0], 1, expected=[100.0, -1.0, [2.0]], **T),
        fn("Butterfly", "replicate", [0, 95, 100, 105], [0, 0, 5, 0], 0, expected=[0.0, 0.0, [1.0, -2.0, 1.0]], **T),
        fn("Just a line: bond and stock", "replicate", [0], [3], 2, expected=[3.0, 2.0, []], **T),
        fn("A zero weight at a non-kink", "replicate", [0, 50, 100], [10, 20, 30], 0.2, expected=[10.0, 0.2, [0.0, 0.0]], **T),
        fn("Capped short put shape", "replicate", [0, 40, 80, 120], [-40, 0, 0, 10], -0.5, **T),
    ]
    for i in range(3):
        xs, ys, fs = _payoff(rng, rng.randint(2, 12))
        t.append(fn(f"Random payoff #{i + 1}", "replicate", xs, ys, fs, hidden=True, **T))

    S, Tm, r, q, v = 100.0, 1.0, 0.05, 0.0, 0.2
    c100 = _bs_call(S, 100, Tm, r, q, v)
    t += [
        fn("Price a straddle from one call", "replication_price", [0, 100], [100, 0], 1, S, Tm, r, q, [10.45], **T),
        # straddle = C + P and P = C - S + K e^{-rT}: 2C - S + 100 e^{-rT}
        fn("Straddle from the BS call", "replication_price", [0, 100], [100, 0], 1, S, Tm, r, q, [c100],
           expected=2 * c100 - S + 100 * math.exp(-r * Tm), **T),
        fn("A forward: the line S - K", "replication_price", [0], [-95], 1, 100, 2, 0.03, 0.01, [],
           expected=100 * math.exp(-0.02) - 95 * math.exp(-0.06), **T),
    ]
    for i in range(3):
        xs, ys, fs = _payoff(rng, rng.randint(1, 10))
        S = round(rng.uniform(20, 150), 2)
        Tm, r, q, v = round(rng.uniform(0.1, 3), 3), round(rng.uniform(-0.01, 0.08), 4), round(rng.uniform(0, 0.04), 4), round(rng.uniform(0.1, 0.6), 3)
        calls = [round(_bs_call(S, k, Tm, r, q, v), 8) for k in xs[1:]]
        t.append(fn(f"Random price #{i + 1}", "replication_price", xs, ys, fs, S, Tm, r, q, calls, hidden=True, **T))

    t += [
        fn("Follow-up: straddle from puts", "replicate_puts", [0, 100], [100, 0], 1, expected=[-100.0, 1.0, [2.0]], **F, **T),
        fn("Follow-up: bull spread from puts", "replicate_puts", [0, 90, 110], [0, 0, 20], 0,
           expected=[20.0, 0.0, [1.0, -1.0]], **F, **T),
        fn("Follow-up: a line", "replicate_puts", [0], [3], 2, expected=[3.0, 2.0, []], **F, **T),
    ]
    for i in range(3):
        xs, ys, fs = _payoff(rng, rng.randint(2, 15))
        t.append(fn(f"Follow-up: random payoff #{i + 1}", "replicate_puts", xs, ys, fs, hidden=True, **F, **T))
    return t
