import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}


def tests():
    rng = random.Random(303)
    t = [
        fn("40% hit rate, winners three times the losers", "expectancy", 0.4, 3.0, 1.0, expected=0.6, **T),
        fn("90% hit rate, one loss wipes out ten wins", "expectancy", 0.9, 1.0, 10.0, expected=-0.1, **T),
        fn("A fair coin at even money", "expectancy", 0.5, 1.0, 1.0, expected=0.0, **T),
        # the die game: +1 on five faces, -4 on a six
        fn("Die game: +1 on five faces, -4 on a six", "expectancy", 5 / 6, 1.0, 4.0, expected=1 / 6, **T),
        fn("Never wins", "expectancy", 0.0, 2.0, 1.5, expected=-1.5, **T),
        fn("Break-even with 3-to-1 winners", "breakeven_hit_rate", 3.0, 1.0, expected=0.25, **T),
        fn("Break-even at even money", "breakeven_hit_rate", 1.0, 1.0, expected=0.5, **T),
        fn("Break-even when losses are ten times the wins", "breakeven_hit_rate", 1.0, 10.0, expected=10 / 11, **T),
        fn("Break-even for the die game", "breakeven_hit_rate", 1.0, 4.0, expected=0.8, **T),
    ]
    for i in range(3):
        t.append(fn(f"Random expectancy #{i + 1}", "expectancy", round(rng.uniform(0.05, 0.95), 3),
                    round(rng.uniform(0.2, 9.0), 2), round(rng.uniform(0.2, 9.0), 2), hidden=True, **T))
    for i in range(3):
        t.append(fn(f"Random break-even #{i + 1}", "breakeven_hit_rate", round(rng.uniform(0.2, 9.0), 2),
                    round(rng.uniform(0.2, 9.0), 2), hidden=True, **T))

    t += [
        # mean 0.2, sd 2 * sqrt(0.24)
        fn("Follow-up: 60% at even money, one bet", "sharpe_per_bet", 0.6, 1.0, 1.0,
           expected=0.2 / (2 * math.sqrt(0.24)), **F),
        # mean 0.6, sd 4 * sqrt(0.24)
        fn("Follow-up: 40% with 3-to-1 winners, one bet", "sharpe_per_bet", 0.4, 3.0, 1.0,
           expected=0.6 / (4 * math.sqrt(0.24)), **F),
        fn("Follow-up: no edge, one bet", "sharpe_per_bet", 0.5, 2.0, 2.0, expected=0.0, **F),
        fn("Follow-up: a certain win has no Sharpe ratio", "sharpe_per_bet", 1.0, 1.0, 1.0, expected=None,
           tag="Follow-up"),
        fn("Follow-up: a certain loss has no Sharpe ratio", "sharpe_per_bet", 0.0, 1.0, 2.0, expected=None,
           tag="Follow-up"),
        fn("Follow-up: 60% at even money, 100 bets a year", "annual_sharpe_from_bets", 0.6, 1.0, 1.0, 100,
           expected=2 / (2 * math.sqrt(0.24)), **F),
        fn("Follow-up: 51% at even money, 10,000 bets a year", "annual_sharpe_from_bets", 0.51, 1.0, 1.0, 10000,
           expected=0.02 / (2 * math.sqrt(0.51 * 0.49)) * 100, **F),
        fn("Follow-up: 40% with 3-to-1 winners, 50 bets a year", "annual_sharpe_from_bets", 0.4, 3.0, 1.0, 50,
           expected=0.15 * math.sqrt(50 / 0.24), **F),
        fn("Follow-up: 55% at even money, 100 bets a year", "annual_sharpe_from_bets", 0.55, 1.0, 1.0, 100,
           expected=0.5 / math.sqrt(0.2475), **F),
        fn("Follow-up: certain outcome, any number of bets", "annual_sharpe_from_bets", 1.0, 2.0, 1.0, 250,
           expected=None, tag="Follow-up"),
    ]
    for i in range(3):
        t.append(fn(f"Follow-up: random bet #{i + 1}", "sharpe_per_bet", round(rng.uniform(0.05, 0.95), 3),
                    round(rng.uniform(0.2, 9.0), 2), round(rng.uniform(0.2, 9.0), 2), hidden=True, **F))
    for i in range(3):
        t.append(fn(f"Follow-up: random year of bets #{i + 1}", "annual_sharpe_from_bets",
                    round(rng.uniform(0.05, 0.95), 3), round(rng.uniform(0.2, 9.0), 2),
                    round(rng.uniform(0.2, 9.0), 2), rng.randint(5, 20000), hidden=True, **F))
    return t
