import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}

COIN = {"H": 0.5, "T": 0.5}
D6 = {str(k): 1 / 6 for k in range(1, 7)}


def _probs(rng, symbols):
    """Random probabilities that are multiples of 0.05 and add up to 1."""
    cuts = sorted(rng.sample(range(1, 20), len(symbols) - 1))
    parts = [b - a for a, b in zip([0] + cuts, cuts + [20])]
    return {s: p / 20 for s, p in zip(symbols, parts)}


def _pattern(rng, symbols, length):
    """Half the time a periodic pattern (lots of self-overlap), otherwise uniform random symbols."""
    if rng.random() < 0.5:
        unit = "".join(rng.choice(symbols) for _ in range(rng.randint(1, 3)))
        return (unit * length)[:length]
    return "".join(rng.choice(symbols) for _ in range(length))


def _rarity(pattern, probs):
    """1 / P(pattern): the long-run number of draws per occurrence."""
    x = 1.0
    for c in pattern:
        x /= probs[c]
    return x


def tests():
    rng = random.Random(11)
    t = [
        fn("A 6 then a 5 on a fair die", "expected_wait", "65", D6, expected=36.0, **T),
        fn("Two 6s on a fair die", "expected_wait", "66", D6, expected=42.0, **T),
        fn("HTH with a fair coin", "expected_wait", "HTH", COIN, expected=10.0, **T),
        fn("HHH with a fair coin", "expected_wait", "HHH", COIN, expected=14.0, **T),
        fn("THH with a fair coin", "expected_wait", "THH", COIN, expected=8.0, **T),
        fn("HTH with a biased coin", "expected_wait", "HTH", {"H": 0.6, "T": 0.4}, expected=155 / 18, **T),
        fn("Only one symbol exists", "expected_wait", "AAA", {"A": 1.0}, expected=3.0, **T),
        fn("A monkey types ABA on 26 equally likely keys", "expected_wait", "ABA",
           {chr(65 + k): 1 / 26 for k in range(26)}, expected=17602.0, **T),
        fn("Follow-up: THH against HHH", "prob_first", "THH", "HHH", COIN, expected=0.875, **F),
        fn("Follow-up: THH against HHT", "prob_first", "THH", "HHT", COIN, expected=0.75, **F),
        fn("Follow-up: 65 against 66 on a fair die", "prob_first", "65", "66", D6, expected=0.5, **F),
        fn("Follow-up: HH before the first T, biased coin", "prob_first", "HH", "T", {"H": 0.7, "T": 0.3},
           expected=0.49, **F),
    ]
    for name, periodic in (("Random pattern with mixed symbols", False), ("Random periodic pattern", True)):
        while True:
            symbols = "ABCD"[:rng.randint(3, 4)]
            probs = _probs(rng, symbols)
            if periodic:                        # a unit of 2 or 3 symbols repeated: overlaps at every multiple of the unit
                unit = "".join(rng.choice(symbols) for _ in range(rng.randint(2, 3)))
                pattern = (unit * 4)[:rng.randint(5, 8)]
            else:
                pattern = "".join(rng.choice(symbols) for _ in range(rng.randint(4, 6)))
            # at least two different symbols, and a moderate wait so a float linear solve stays well inside the tolerance
            if len(set(pattern)) >= 2 and _rarity(pattern, probs) <= 5000:
                break
        t.append(fn(name, "expected_wait", pattern, probs, hidden=True, **T))
    t.append(fn("Long run of one symbol, biased coin", "expected_wait", "T" * 12, {"H": 0.35, "T": 0.65}, hidden=True, **T))
    t.append(fn("Long alternating pattern", "expected_wait", "HTHTHTHTHT", {"H": 0.45, "T": 0.55}, hidden=True, **T))
    made = 0
    while made < 4:
        symbols = "ABC"[:rng.randint(2, 3)]
        a = _pattern(rng, symbols, rng.randint(2, 6))
        b = _pattern(rng, symbols, rng.randint(2, 6))
        if a in b or b in a:                    # the statement rules out one pattern inside the other
            continue
        made += 1
        t.append(fn(f"Random race #{made}", "prob_first", a, b, _probs(rng, symbols), hidden=True, **F))
    return t
