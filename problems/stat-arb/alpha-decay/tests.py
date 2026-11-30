import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-15}
FU = {"tag": "Follow-up"}
K1 = 1 - 2 / math.e            # the cost fraction that puts the optimum at exactly one decay time


def tests():
    rng = random.Random(9513)
    t = [
        fn("Optimum at one decay time", "optimal_holding", 0.01, 5.0, K1 * 0.05, expected=[5.0, 0.01 / math.e], **T),
        fn("Same, in other units", "optimal_holding", 2e-4, 20.0, K1 * 4e-3, expected=[20.0, 2e-4 / math.e], **T),
        fn("Costs equal the whole alpha: never trade", "optimal_holding", 0.01, 5.0, 0.05, expected=None),
        fn("Costs above the alpha", "optimal_holding", 0.01, 5.0, 0.08, expected=None),
        fn("A tiny cost: hold briefly", "optimal_holding", 1.0, 1.0, 1e-12, **T),
        fn("A cost close to the whole alpha: hold long", "optimal_holding", 1.0, 1.0, 0.999999, **T),
        fn("Daily signal, 3-day decay, 5 bp cost", "optimal_holding", 0.001, 3.0, 0.0005, **T),
    ]
    for i in range(3):
        a0, tau = round(rng.uniform(1e-4, 5e-3), 6), round(rng.uniform(0.5, 60), 3)
        t.append(fn(f"Optimal holding, hidden #{i + 1}", "optimal_holding", a0, tau, round(a0 * tau * rng.uniform(0.001, 0.95), 8),
                    hidden=True, **T))
    t += [
        fn("Follow-up: a tie between two and three periods", "best_rebalance_period", 1.0, 0.5, 1.0, expected=[2, 0.25], **FU, **T),
        fn("Follow-up: never profitable", "best_rebalance_period", 1.0, 0.5, 2.0, expected=None, **FU),
        fn("Follow-up: almost free trading: rebalance every period", "best_rebalance_period", 1.0, 0.5, 1e-9,
           expected=[1, 1.0 - 1e-9], **FU, **T),
        fn("Follow-up: slow decay", "best_rebalance_period", 0.002, 0.97, 0.01, **FU, **T),
        fn("Follow-up: fast decay, costly", "best_rebalance_period", 0.004, 0.3, 0.005, **FU, **T),
    ]
    for i in range(4):
        a0, rho = round(rng.uniform(1e-4, 5e-3), 6), round(rng.uniform(0.2, 0.995), 4)
        A = a0 / (1 - rho)
        t.append(fn(f"Follow-up: best period, hidden #{i + 1}", "best_rebalance_period", a0, rho, round(A * rng.uniform(0.01, 0.9), 8),
                    hidden=True, **FU, **T))
    return t
