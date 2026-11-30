import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up"}
FT = {"tag": "Follow-up", "rtol": 1e-9}

POS = [0, 1, 1, 2, 0, -1, -1, 1, 0, 0, -3]
RET = [0.01, 0.02, -0.01, 0.01, 0.03, 0.01, -0.02, -0.01, 0.02, 0.01, 0.01]


def _positions(rng, n, stay=0.7):
    """A sticky random position path with flats, flips and resizes."""
    out, side = [], 0
    for _ in range(n):
        if rng.random() > stay:
            side = rng.choice([-1, 0, 1])
        out.append(side * rng.randint(1, 4))
    return out


def tests():
    rng = random.Random(97)
    t = [
        fn("Statement example: count", "count_bets", POS, expected=4),
        fn("Statement example: holding period", "average_holding", POS, expected=1.75, **T),
        fn("Statement example: longs", "ratio_of_longs", POS, expected=0.5, **T),
        fn("Resizing is not a new bet", "count_bets", [1, 3, 2, 5, -1, -4], expected=2),
        fn("A flip with no flat period in between", "count_bets", [1, -1, 1, -1], expected=4),
        fn("Always flat: no bets", "count_bets", [0, 0, 0], expected=0),
        fn("Always flat: no holding period", "average_holding", [0, 0, 0], expected=None),
        fn("Empty: no ratio of longs", "ratio_of_longs", [], expected=None),
    ]
    for i, (n, stay) in enumerate([(60, 0.6), (400, 0.85)]):
        pos = _positions(rng, n, stay)
        t.append(fn(f"Random positions #{i + 1}: count", "count_bets", pos, hidden=True))
        t.append(fn(f"Random positions #{i + 1}: holding period", "average_holding", pos, hidden=True, **T))
        t.append(fn(f"Random positions #{i + 1}: longs", "ratio_of_longs", pos, hidden=True, **T))

    t += [
        fn("Follow-up: hit ratio, statement example", "hit_ratio", POS, RET, expected=0.5, **FT),
        fn("Follow-up: a bet that breaks even is not a hit", "hit_ratio", [1, 1], [0.01, -0.01], expected=0.0, **FT),
        # short bet earns 0.02 + 0.04, long bet loses 0.01
        fn("Follow-up: a short bet wins when the market falls", "hit_ratio", [-2, -2, 0, 1], [-0.01, -0.02, 0.05, -0.01],
           expected=0.5, **FT),
        fn("Follow-up: no bets, no hit ratio", "hit_ratio", [0, 0], [0.01, 0.02], expected=None, **F),
        fn("Follow-up: concentration, statement example", "returns_concentration",
           [0.05, -0.01, 0.01, 0.01, -0.02, 0.01], expected=0.25, **FT),
        fn("Follow-up: equal gains are not concentrated", "returns_concentration", [0.01, -0.03, 0.01, 0.01, 0.01],
           expected=0.0, **FT),
        fn("Follow-up: one winning period", "returns_concentration", [0.02, -0.01, 0.0, -0.03], expected=None, **F),
        fn("Follow-up: one day makes the year", "returns_concentration", [0.2, 0.001, -0.004, 0.001, 0.001, -0.002, 0.001],
           **FT),
    ]
    for i, (n, stay) in enumerate([(80, 0.6), (500, 0.8)]):
        pos = _positions(rng, n, stay)
        ret = [round(rng.gauss(0.0005, 0.01), 4) + 0.0 for _ in range(n)]
        t.append(fn(f"Follow-up: random hit ratio #{i + 1}", "hit_ratio", pos, ret, hidden=True, **FT))
    t.append(fn("Follow-up: random concentration, fat tails", "returns_concentration",
                [round(rng.gauss(0.0, 0.004) * (10.0 if rng.random() < 0.05 else 1.0), 4) + 0.0 for _ in range(250)],
                hidden=True, **FT))
    return t
