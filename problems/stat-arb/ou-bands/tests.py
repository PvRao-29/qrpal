import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-15}
TB = {"rtol": 1e-8, "atol": 1e-15}
ERFI1 = 1.6504257587975428                         # erfi(1)
U_MAX, D_MAX = 0.92413887300459176701, 0.54104422463518169847   # Dawson's function peaks at U_MAX, value D_MAX


def tests():
    rng = random.Random(9509)
    t = [
        fn("Passage time, a = sigma / sqrt(kappa)", "passage_time", 1.0, 1.0, 1.0, expected=math.pi * ERFI1, **T),
        fn("Passage time scales as 1/kappa in calendar time", "passage_time", 1.0, 4.0, 2.0, expected=math.pi * ERFI1 / 4, **T),
        fn("A narrow band", "passage_time", 0.01, 2.0, 0.3, **T),
        fn("A wide band", "passage_time", 3.0, 1.0, 0.8, **T),
        fn("Profit rate at a = 1, cost 0.5", "profit_rate", 1.0, 0.5, 1.0, 1.0, expected=1.5 / (math.pi * ERFI1), **T),
        fn("A band too narrow to pay its costs", "profit_rate", 0.2, 0.5, 1.0, 1.0, **T),
        # the cost that puts the optimum exactly at the peak of Dawson's function
        fn("Optimum at Dawson's peak", "optimal_band", 2 * (U_MAX - D_MAX), 1.0, 1.0,
           expected=[U_MAX, math.exp(-U_MAX ** 2) / math.sqrt(math.pi)], **TB),
        fn("Same optimum, scaled", "optimal_band", 2 * (U_MAX - D_MAX) * 0.5 / 3, 9.0, 0.5,
           expected=[U_MAX * 0.5 / 3, 0.5 * 3 * math.exp(-U_MAX ** 2) / math.sqrt(math.pi)], **TB),
        fn("Daily spread, cost 2 bp of the spread's units", "optimal_band", 0.02, 25.0, 0.6, **TB),
        fn("Tiny cost: the band shrinks like the cube root", "optimal_band", 1e-6, 1.0, 1.0, **TB),
        fn("Expensive trading: a wide band", "optimal_band", 16.0, 1.0, 2.0, **TB),
    ]
    for i in range(4):
        kappa, sigma = round(rng.uniform(0.5, 60), 3), round(rng.uniform(0.05, 3), 3)
        cost = round(rng.uniform(0.02, 6) * sigma / math.sqrt(kappa), 5)
        t.append(fn(f"Optimal band, hidden #{i + 1}", "optimal_band", cost, kappa, sigma, hidden=True, **TB))
    for i in range(3):
        kappa, sigma = round(rng.uniform(0.5, 60), 3), round(rng.uniform(0.05, 3), 3)
        a = round(rng.uniform(0.05, 4) * sigma / math.sqrt(kappa), 5)
        t.append(fn(f"Passage time, hidden #{i + 1}", "passage_time", a, kappa, sigma, hidden=True, **T))
        t.append(fn(f"Profit rate, hidden #{i + 1}", "profit_rate", a, round(a * rng.uniform(0.1, 1.5), 5), kappa, sigma, hidden=True, **T))
    return t
