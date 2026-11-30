import random
from engine.spec import fn

X = {"rtol": 1e-14, "atol": 0.0}
P = {"rtol": 1e-14, "atol": 1e-300}
C = {"rtol": 1e-9, "atol": 1e-12}
F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(516)
    vdc2 = [i / 16 for i in range(1, 16)]
    t = [
        fn("Zero", "van_der_corput", 0, 2, expected=0.0, **X),
        fn("Base 2, n = 6", "van_der_corput", 6, 2, expected=0.375, **X),          # 110 -> 0.011
        fn("Base 3, n = 5", "van_der_corput", 5, 3, expected=7 / 9, **X),          # 12 -> 0.21
        fn("Base 10, n = 1234", "van_der_corput", 1234, 10, expected=0.4321, **X),
        fn("First three Halton points", "halton", 3, 3,
           expected=[[0.5, 1 / 3, 0.2], [0.25, 2 / 3, 0.4], [0.75, 1 / 9, 0.6]], **P),
        fn("One point", "star_discrepancy", [0.5], expected=0.5, **X),
        fn("Two midpoints", "star_discrepancy", [0.25, 0.75], expected=0.25, **X),
        # just below 0.9 nothing is counted yet, so the error there is 0.9; |1 - 0.9| on the right is only 0.1
        fn("Look on both sides of a point", "star_discrepancy", [0.9], expected=0.9, **X),
        fn("Van der Corput, 15 points", "star_discrepancy", [0.5, 0.25, 0.75, 0.125, 0.625, 0.375, 0.875, 0.0625,
                                                             0.5625, 0.3125, 0.8125, 0.1875, 0.6875, 0.4375, 0.9375],
           expected=1 / 16, **X),
    ]
    t += [
        fn("Hidden: a huge index", "van_der_corput", 10 ** 15, 3, hidden=True, **X),
        fn("Hidden: base 2, all ones", "van_der_corput", 2 ** 52 - 1, 2, hidden=True, **X),
        fn("Hidden: base 7", "van_der_corput", rng.randint(10 ** 5, 10 ** 9), 7, hidden=True, **X),
        fn("Hidden: Halton in five dimensions", "halton", 200, 5, hidden=True, **P),
        fn("Hidden: Halton in twenty dimensions", "halton", 30, 20, hidden=True, **P),
        fn("Hidden: random points", "star_discrepancy", [rng.random() for _ in range(300)], hidden=True, **X),
        fn("Hidden: ties", "star_discrepancy", [0.2, 0.2, 0.2, 0.7, 0.7], hidden=True, **X),
        fn("Hidden: a regular grid", "star_discrepancy", [(2 * i + 1) / 200 for i in range(100)], hidden=True, **X),
        fn("Hidden: van der Corput base 3, 500 points", "star_discrepancy", [_vdc3(i) for i in range(1, 501)], hidden=True, **X),
    ]
    t += [
        # bases 47 and 53: points k/47 and k/53 for k < 47 lie on one line through the origin
        fn("Follow-up: large bases, first 40 points", "halton_correlation", 40, 14, 15, expected=1.0, **C, **F),
        fn("Follow-up: bases 2 and 3", "halton_correlation", 100, 0, 1, **C, **F),
        fn("Follow-up: large bases, 1000 points", "halton_correlation", 1000, 14, 15, **C, **F),
        fn("Follow-up: hidden bases 29 and 31", "halton_correlation", 25, 9, 10, hidden=True, **C, **F),
        fn("Follow-up: hidden bases 61 and 67, longer run", "halton_correlation", 300, 17, 18, hidden=True, **C, **F),
        fn("Follow-up: hidden random pair", "halton_correlation", rng.randint(50, 500), rng.randint(0, 3), rng.randint(4, 8),
           hidden=True, **C, **F),
    ]
    return t


def _vdc3(i):
    num, den = 0, 1
    while i:
        i, d = divmod(i, 3)
        num, den = num * 3 + d, den * 3
    return num / den
