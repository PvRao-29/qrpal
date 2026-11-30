import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-9}


def _trade(rng):
    """A random trade: (price, mid, later_mid, side) with the price near the mid and a small later move."""
    mid = round(rng.uniform(5, 500), 2)
    price = round(mid * (1 + rng.uniform(-0.002, 0.002)), 4)
    later = round(mid * (1 + rng.uniform(-0.003, 0.003)), 4)
    return price, mid, later, rng.choice("BS")


def tests():
    rng = random.Random(311)
    t = [
        fn("A four basis point market", "quoted_spread_bps", 99.98, 100.02, expected=4.0, **T),
        fn("One cent on a ten-dollar stock: relative to the mid, not the bid", "quoted_spread_bps", 10.0, 10.01, expected=100 / 10.005, **T),
        fn("A buy at the ask pays the quoted spread", "effective_spread_bps", 100.02, 100, "B", expected=4.0, **T),
        fn("A sell at the bid pays it too", "effective_spread_bps", 99.98, 100, "S", expected=4.0, **T),
        fn("Price improvement: a buy inside the quotes", "effective_spread_bps", 100.01, 100, "B", expected=2.0, **T),
        fn("A sell above the mid has a negative effective spread", "effective_spread_bps", 50.01, 50, "S", expected=-4.0, **T),
        fn("The mid moved part of the way", "realised_spread_bps", 100.02, 100.015, "B", 100, expected=1.0, **T),
        fn("The mid ran through the trade price", "realised_spread_bps", 100.02, 100.05, "B", 100, expected=-6.0, **T),
        fn("A sell followed by a falling mid", "realised_spread_bps", 99.99, 99.97, "S", 100, expected=-4.0, **T),
    ]
    bid = round(rng.uniform(5, 500), 2)
    t.append(fn("Random quote", "quoted_spread_bps", bid, round(bid + rng.randint(1, 60) / 100, 2), hidden=True, **T))
    for i in range(2):
        price, mid, later, side = _trade(rng)
        t.append(fn(f"Random effective spread #{i + 1}", "effective_spread_bps", price, mid, side, hidden=True, **T))
    for i in range(2):
        price, mid, later, side = _trade(rng)
        t.append(fn(f"Random realised spread #{i + 1}", "realised_spread_bps", price, later, side, mid, hidden=True, **T))
    t += [
        fn("The mid rose after a buy", "price_impact_bps", 100, 100.015, "B", expected=1.5, **F),
        fn("The mid fell after a sell", "price_impact_bps", 100, 99.97, "S", expected=3.0, **F),
        fn("The mid fell after a buy: negative impact", "price_impact_bps", 100, 99.99, "B", expected=-1.0, **F),
        fn("The provider keeps what the mid did not take", "realised_from_impact", 4.0, 1.5, expected=1.0, **F),
        fn("Impact larger than the half-spread: the provider loses", "realised_from_impact", 4.0, 5.0, expected=-6.0, **F),
    ]
    for i in range(2):
        price, mid, later, side = _trade(rng)
        t.append(fn(f"Random impact #{i + 1}", "price_impact_bps", mid, later, side, hidden=True, **F))
    t.append(fn("Random identity", "realised_from_impact", round(rng.uniform(0.5, 30), 3), round(rng.uniform(-10, 20), 3), hidden=True, **F))
    return t
