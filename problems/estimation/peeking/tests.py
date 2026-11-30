import math
import random
from engine.spec import fn

T = {"rtol": 1e-6, "atol": 1e-12}
Z975 = 1.959963984540054


def _looks(rng, K):
    out, n = [], rng.randint(5, 50)
    for _ in range(K):
        out.append(n)
        n += max(1, round(n * rng.uniform(0.05, 1.0)), rng.randint(1, 30))
    return out


def tests():
    rng = random.Random(4513)
    t = [
        fn("One look is an ordinary test", "peeking_type1", [50], Z975, expected=0.05, **T),
        fn("One look at z = 2.5", "peeking_type1", [10], 2.5, expected=math.erfc(2.5 / math.sqrt(2)), **T),
        fn("A threshold of zero always rejects", "peeking_type1", [1, 2, 3], 0.0, expected=1.0, **T),
        fn("Two equal looks at 1.96", "peeking_type1", [1, 2], Z975, **T),
        fn("Five equal looks at 1.96", "peeking_type1", [1, 2, 3, 4, 5], Z975, **T),
        fn("Only the ratios matter", "peeking_type1", [100, 200, 300, 400, 500], Z975, **T),
        fn("Unequal looks", "peeking_type1", [10, 25, 60, 100], 2.2, **T),
        fn("Twenty daily looks", "peeking_type1", list(range(1, 21)), Z975, **T),
        fn("A strict threshold", "peeking_type1", [5, 6, 7, 8, 9, 10], 4.0, **T),
        fn("Pocock with one look is the z quantile", "pocock_constant", 1, 0.05, expected=Z975, **T),
        fn("Pocock, two looks", "pocock_constant", 2, 0.05, **T),
        fn("Pocock, five looks", "pocock_constant", 5, 0.05, **T),
    ]
    for i in range(5):
        K = rng.randint(2, 20)
        t.append(fn(f"Random looks, hidden #{i + 1}", "peeking_type1", _looks(rng, K), round(rng.uniform(1.5, 4.0), 3),
                    hidden=True, **T))
    t.append(fn("Pocock, three looks at 1%, hidden", "pocock_constant", 3, 0.01, hidden=True, **T))
    t.append(fn("Pocock, ten looks, hidden", "pocock_constant", 10, 0.05, hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: one look", "crossing_probability", [30], [2.0], expected=math.erfc(2 / math.sqrt(2)), **F, **T),
        fn("Follow-up: a first look that never rejects", "crossing_probability", [10, 20], [40.0, Z975], expected=0.05, **F, **T),
        fn("Follow-up: falling boundaries", "crossing_probability", [1, 2, 3, 4], [4.0, 2.8, 2.3, 2.0], **F, **T),
        fn("Follow-up: rising boundaries", "crossing_probability", [20, 40, 80], [1.8, 2.2, 2.6], **F, **T),
        fn("Follow-up: O'Brien-Fleming, one look", "obrien_fleming_constant", 1, 0.05, expected=Z975, **F, **T),
        fn("Follow-up: O'Brien-Fleming, four looks", "obrien_fleming_constant", 4, 0.05, **F, **T),
    ]
    for i in range(3):
        K = rng.randint(2, 15)
        looks = _looks(rng, K)
        t.append(fn(f"Follow-up: random boundaries, hidden #{i + 1}", "crossing_probability", looks,
                    [round(rng.uniform(1.8, 4.0), 3) for _ in looks], hidden=True, **F, **T))
    t.append(fn("Follow-up: O'Brien-Fleming, five looks at 1%, hidden", "obrien_fleming_constant", 5, 0.01, hidden=True, **F, **T))
    return t
