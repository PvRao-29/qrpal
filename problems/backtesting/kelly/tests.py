import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}
E = {"rtol": 1e-6, "tag": "Follow-up"}


def tests():
    rng = random.Random(59)
    t = [
        fn("Even odds, p = 0.6", "kelly_binary", 0.6, 1.0, expected=0.2, **T),                    # 2p - 1
        fn("Odds of 2 to 1, p = 0.9", "kelly_binary", 0.9, 2.0, expected=0.85, **T),
        fn("Unfavourable bet is floored at zero", "kelly_binary", 0.4, 1.0, expected=0.0, **T),
        fn("A sure thing", "kelly_binary", 1.0, 3.0, expected=1.0, **T),
        fn("Long shot with an edge", "kelly_binary", 0.1, 15.0, expected=0.04, **T),              # 0.1 - 0.9 / 15
        fn("Die game: +1 on five faces, -4 on a six", "kelly_two_outcome", 5 / 6, 1.0, 4.0, expected=1 / 24, **T),
        fn("Small symmetric edge needs leverage", "kelly_two_outcome", 0.5, 0.2, 0.1, expected=2.5, **T),
        fn("Continuous: 8% drift, 20% vol", "kelly_continuous", 0.08, 0.2, expected=2.0, **T),
        fn("Continuous: negative drift means short", "kelly_continuous", -0.02, 0.1, expected=-2.0, **T),
    ]
    for i in range(2):
        t.append(fn(f"Random binary bet #{i + 1}", "kelly_binary", round(rng.uniform(0.05, 0.95), 3),
                    round(rng.uniform(0.2, 8.0), 2), hidden=True, **T))
    for i in range(3):
        p, gain = round(rng.uniform(0.3, 0.9), 3), round(rng.uniform(0.01, 0.5), 3)
        loss = round(gain * rng.uniform(0.3, 1.2), 3)
        t.append(fn(f"Random two-outcome return #{i + 1}", "kelly_two_outcome", p, gain, loss, hidden=True, **T))
    t.append(fn("Random drift and vol", "kelly_continuous", round(rng.uniform(0.02, 0.3), 3),
                round(rng.uniform(0.05, 0.6), 3), hidden=True, **T))

    t += [
        fn("Follow-up: the die game as data", "empirical_kelly", [1, 1, 1, 1, 1, -4], expected=1 / 24, **E),
        # 60% +10%, 40% -10% -> p / loss - q / gain = 6 - 4
        fn("Follow-up: 60/40 on +-10%", "empirical_kelly", [0.1, 0.1, 0.1, -0.1, -0.1], expected=2.0, **E),
        fn("Follow-up: no losing period", "empirical_kelly", [0.02, 0.01], expected=None, tag="Follow-up"),
        fn("Follow-up: zero mean", "empirical_kelly", [0.1, -0.1], expected=0.0, **E),
        fn("Follow-up: losing backtest", "empirical_kelly", [-0.01, -0.02, 0.01], expected=0.0, **E),
        # first-order condition is the quadratic 0.35 - 0.2 f - 0.0375 f^2 = 0
        fn("Follow-up: three different outcomes", "empirical_kelly", [0.5, -0.25, 0.1],
           expected=(math.sqrt(0.0925) - 0.2) / 0.075, **E),
    ]
    # hidden: a symmetric sample, a short-volatility sample (small gains, rare large losses), a long-shot sample
    sym = [round(rng.gauss(0.002, 0.02), 4) + 0.0 for _ in range(250)]
    short_vol = [round(0.015 + rng.gauss(0, 0.004), 4) + 0.0 if rng.random() > 0.03 else round(-rng.uniform(0.1, 0.3), 4)
                 for _ in range(400)]
    long_shot = [round(rng.uniform(2.0, 6.0), 3) if rng.random() < 0.25 else -1.0 for _ in range(300)]
    for name, xs in [("symmetric daily returns", sym), ("small gains, rare large losses", short_vol),
                     ("long shots", long_shot)]:
        t.append(fn(f"Follow-up: {name}", "empirical_kelly", xs, hidden=True, **E))
    return t
