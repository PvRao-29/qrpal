import random
import struct
from engine.spec import fn

X = {"rtol": 0.0, "atol": 0.0}        # doubles must match exactly
F = {"tag": "Follow-up"}


def _random_double(rng):
    """A double with a random bit pattern (finite, below the largest)."""
    while True:
        b = rng.getrandbits(64)
        x = struct.unpack('<d', struct.pack('<Q', b))[0]
        if x == x and abs(x) < 1.7976931348623157e308:
            return x


def tests():
    rng = random.Random(503)
    t = [
        fn("Next after 1", "next_up", 1.0, expected=1.0 + 2.0 ** -52, **X),
        fn("Next after 1.5", "next_up", 1.5, expected=1.5 + 2.0 ** -52, **X),
        fn("Next after -1", "next_up", -1.0, expected=-1.0 + 2.0 ** -53, **X),
        fn("Next after zero", "next_up", 0.0, expected=2.0 ** -1074, **X),
        fn("ulp of 1 is machine epsilon", "ulp", 1.0, expected=2.0 ** -52, **X),
        fn("ulp of 1e16", "ulp", 1e16, expected=2.0, **X),
        fn("0.1 + 0.2 vs 0.3", "ulp_distance", 0.1 + 0.2, 0.3, expected=1),
        fn("One binade", "ulp_distance", 1.0, 2.0, expected=2 ** 52),
        fn("Signed zeros", "ulp_distance", -0.0, 0.0, expected=0),
        fn("Across zero", "ulp_distance", -1.0, 1.0, expected=2 * 1023 * 2 ** 52),
    ]
    t += [
        fn("Hidden: next after -0.0", "next_up", -0.0, hidden=True, **X),
        fn("Hidden: next after the smallest negative subnormal", "next_up", -(2.0 ** -1074), hidden=True, **X),
        fn("Hidden: out of the subnormals", "next_up", 2.0 ** -1022 - 2.0 ** -1074, hidden=True, **X),
        fn("Hidden: just below a power of two", "next_up", 2.0 - 2.0 ** -52, hidden=True, **X),
        fn("Hidden: a negative power of two", "next_up", -8.0, hidden=True, **X),
        fn("Hidden: a big negative number", "next_up", -1.7976931348623157e308, hidden=True, **X),
    ]
    for i in range(4):
        t.append(fn(f"Hidden: random bit pattern #{i + 1}", "next_up", _random_double(rng), hidden=True, **X))
    t += [
        fn("Hidden: ulp of a negative number", "ulp", -3.0, hidden=True, **X),
        fn("Hidden: ulp of a subnormal", "ulp", 3e-320, hidden=True, **X),
        fn("Hidden: ulp of zero", "ulp", 0.0, hidden=True, **X),
        fn("Hidden: ulp of a price", "ulp", 101.37, hidden=True, **X),
    ]
    for i in range(3):
        t.append(fn(f"Hidden: random distance #{i + 1}", "ulp_distance", _random_double(rng), _random_double(rng), hidden=True))
    t += [
        fn("Hidden: subnormals across zero", "ulp_distance", -(2.0 ** -1074), 2.0 ** -1074, hidden=True),
        fn("Hidden: nearby prices", "ulp_distance", 99.99 * 3, 299.97, hidden=True),
        fn("Hidden: equal numbers", "ulp_distance", 7.25, 7.25, hidden=True),
    ]

    t += [
        fn("Follow-up: a third", "round_up_div", 1, 3, expected=0.33333333333333337, **X, **F),
        fn("Follow-up: two thirds", "round_up_div", 2, 3, expected=0.6666666666666667, **X, **F),
        fn("Follow-up: exact", "round_up_div", 1, 2, expected=0.5, **X, **F),
        fn("Follow-up: negative", "round_up_div", -1, 3, expected=-0.3333333333333333, **X, **F),
        fn("Follow-up: zero", "round_up_div", 0, 7, expected=0.0, **X, **F),
        fn("Follow-up: hidden big integers", "round_up_div", 10 ** 40 + 1, 3 * 10 ** 22, hidden=True, **X, **F),
        fn("Follow-up: hidden subnormal result", "round_up_div", 1, 7 * 10 ** 309, hidden=True, **X, **F),
        fn("Follow-up: hidden negative divisor", "round_up_div", 22, -7, hidden=True, **X, **F),
        fn("Follow-up: hidden exact large", "round_up_div", 2 ** 60, 2 ** 7, hidden=True, **X, **F),
    ]
    for i in range(3):
        t.append(fn(f"Follow-up: hidden random #{i + 1}", "round_up_div", rng.randint(-10 ** 18, 10 ** 18),
                    rng.randint(1, 10 ** 12), hidden=True, **X, **F))
    return t
