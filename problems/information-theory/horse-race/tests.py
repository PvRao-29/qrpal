import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
F = {"tag": "Follow-up"}


def _race(rng, m, take):
    """Win probabilities, and odds set from a public belief that differs from them, with a track take."""
    w = [rng.uniform(0.2, 3.0) for _ in range(m)]
    p = [round(x / sum(w), 6) for x in w]
    p[-1] = round(1 - sum(p[:-1]), 6)
    q = [x * math.exp(rng.gauss(0, 0.3)) for x in p]
    odds = [round((1 - take) * sum(q) / x, 3) for x in q]
    return p, odds


def tests():
    rng = random.Random(3504)
    P3, O3 = [0.5, 0.25, 0.25], [2.0, 4.0, 4.0]
    t = [
        fn("Fair odds, proportional bets", "doubling_rate", P3, O3, P3, expected=0.0, **T),
        # 1/2 log2(2/3) + 1/2 log2(4/3) = 1/2 log2(8/9)
        fn("Fair odds, equal bets", "doubling_rate", P3, O3, [1 / 3, 1 / 3, 1 / 3], expected=0.5 * math.log2(8 / 9),
           **T),
        fn("Keeping cash", "doubling_rate", [0.5, 0.5], [2.5, 1.2], [1 / 6, 0.0],
           expected=0.5 * math.log2(1.25) + 0.5 * math.log2(5 / 6), **T),
        fn("Nothing on a horse that can win", "doubling_rate", P3, O3, [0.5, 0.5, 0.0], expected=None),
        fn("Nothing on a horse that cannot win", "doubling_rate", [0.6, 0.4, 0.0], [2.0, 3.0, 50.0], [0.6, 0.4, 0.0],
           **T),
        # uniform 4-for-1 odds: log2 4 - H(p) = 2 - 1.75
        fn("Best rate at 4-for-1 on four horses", "max_rate_fully_invested", [0.5, 0.25, 0.125, 0.125], [4.0] * 4,
           expected=0.25, **T),
        fn("Best rate at fair odds is zero", "max_rate_fully_invested", P3, O3, expected=0.0, **T),
        fn("Best rate with a track take", "max_rate_fully_invested", [0.5, 0.3, 0.2], [1.8, 3.5, 4.5], **T),
        fn("Best rate, one horse cannot win", "max_rate_fully_invested", [0.7, 0.0, 0.3], [1.5, 9.0, 3.0], **T),
        # D(p || uniform) = log2 3 - H(p) = log2 3 - 1.5
        fn("Shortfall of equal bets", "rate_shortfall", P3, O3, [1 / 3, 1 / 3, 1 / 3],
           expected=math.log2(3) - 1.5, **T),
        fn("Same bets, very different odds", "rate_shortfall", P3, [1.5, 10.0, 2.5], [1 / 3, 1 / 3, 1 / 3],
           expected=math.log2(3) - 1.5, **T),
        fn("Shortfall of proportional bets", "rate_shortfall", [0.1, 0.2, 0.7], [5.0, 5.0, 1.2], [0.1, 0.2, 0.7],
           expected=0.0, **T),
        fn("Shortfall when a winner gets nothing", "rate_shortfall", P3, O3, [0.5, 0.5, 0.0], expected=None),
    ]
    for i, (m, take) in enumerate([(5, 0.0), (8, 0.15), (12, 0.25)]):
        p, odds = _race(rng, m, take)
        b = [rng.uniform(0.1, 1) for _ in range(m)]
        b = [x / sum(b) * 0.9 for x in b]
        t.append(fn(f"Random race #{i + 1}: rate of random bets with cash", "doubling_rate", p, odds, b, hidden=True,
                    **T))
        t.append(fn(f"Random race #{i + 1}: best fully invested rate", "max_rate_fully_invested", p, odds,
                    hidden=True, **T))
        bf = [x / 0.9 for x in b]
        t.append(fn(f"Random race #{i + 1}: shortfall", "rate_shortfall", p, odds, bf, hidden=True, **T))
    t.append(fn("Shortfall of a bet one part in a million off", "rate_shortfall", [0.5, 0.5], [3.0, 3.0],
                [0.5 + 1e-6, 0.5 - 1e-6], hidden=True, **T))

    t += [
        # one horse worth backing: the binary Kelly fraction p - q/b with net odds b = 1.5
        fn("Follow-up: back one horse, keep the rest", "kelly_race", [0.5, 0.5], [2.5, 1.2],
           expected=[5 / 6, 1 / 6, 0.0], **F, **T),
        fn("Follow-up: fair odds, no cash needed", "kelly_race", P3, O3, expected=[0.0, 0.5, 0.25, 0.25], **F, **T),
        fn("Follow-up: better than fair odds", "kelly_race", [0.5, 0.5], [3.0, 3.0], expected=[0.0, 0.5, 0.5], **F,
           **T),
        fn("Follow-up: no horse has an edge", "kelly_race", [0.3, 0.7], [3.0, 1.3], expected=[1.0, 0.0, 0.0], **F,
           **T),
        fn("Follow-up: three horses and a track take", "kelly_race", [0.5, 0.3, 0.2], [1.8, 3.5, 4.5], **F, **T),
        fn("Follow-up: two horses worth backing", "kelly_race", [0.4, 0.35, 0.15, 0.1], [3.0, 3.2, 4.0, 5.0], **F,
           **T),
    ]
    for i, (m, take) in enumerate([(4, 0.1), (6, 0.17), (9, 0.2), (7, -0.05)]):
        p, odds = _race(rng, m, take)
        t.append(fn(f"Follow-up: random race #{i + 1}", "kelly_race", p, odds, hidden=True, **F, **T))
    t.append(fn("Follow-up: a horse that cannot win", "kelly_race", [0.45, 0.0, 0.55], [2.5, 30.0, 1.7], hidden=True,
                **F, **T))
    return t
