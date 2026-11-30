import math
import random
from engine.spec import fn

T = {"rtol": 1e-8, "atol": 1e-300}     # tiny informations must be right relative to their size
M = {"rtol": 1e-8, "atol": 1e-12}      # matrix entries and bounds are of order one; zeros only need to be small


def tests():
    rng = random.Random(4505)
    t = [
        fn("Only the sign: one cut at the mean", "binned_information", [0.0], 0.0, 1.0, expected=2 / math.pi, **T),
        fn("Sign only, sigma = 2", "binned_information", [5.0], 5.0, 2.0, expected=2 / math.pi / 4, **T),
        fn("No cuts: no information", "binned_information", [], 0.0, 1.0, expected=0.0, **T),
        fn("A cut one sd above the mean", "binned_information", [1.0], 0.0, 1.0, **T),
        fn("Quartile bins", "binned_information", [-0.6744897501960817, 0.0, 0.6744897501960817], 0.0, 1.0, **T),
        fn("Rounding to whole units", "binned_information", [k + 0.5 for k in range(-6, 6)], 0.3, 1.0, **T),
        # every cut is 29+ sd below the mean: the information is ~1e-182 and must be right to 8 digits
        fn("The mean far above every cut", "binned_information", [0.0, 1.0], 30.0, 1.0, **T),
        fn("Cuts 35 sd out on both sides", "binned_information", [-35.0, -34.0, 34.5, 35.0], 0.0, 1.0, **T),
    ]
    for i in range(4):
        k = rng.randint(1, 8)
        cuts = sorted(round(rng.uniform(-3, 3), 3) for _ in range(k))
        t.append(fn(f"Random bins, hidden #{i + 1}", "binned_information", cuts, round(rng.uniform(-2, 2), 3),
                    round(rng.uniform(0.3, 3), 3), hidden=True, **T))
    t.append(fn("Far tail bins, hidden", "binned_information", [8.0, 9.0, 12.0], -4.0, 0.5, hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: matrix, sign only", "binned_information_matrix", [0.0], 0.0, 1.0,
           expected=[[2 / math.pi, 0.0], [0.0, 0.0]], **F, **M),
        fn("Follow-up: matrix, symmetric cuts", "binned_information_matrix", [-1.0, 1.0], 0.0, 1.0, **F, **M),
        fn("Follow-up: matrix, lopsided cuts", "binned_information_matrix", [-0.5, 0.2, 1.8], 0.4, 1.5, **F, **M),
        fn("Follow-up: bound, sign only", "binned_crb", [0.0], 0.0, 1.0, 100, expected=[math.pi / 200, None], **F, **M),
        fn("Follow-up: bound, no cuts", "binned_crb", [], 0.0, 1.0, 10, expected=[None, None], **F, **M),
        fn("Follow-up: bound, symmetric cuts", "binned_crb", [-1.0, 1.0], 0.0, 1.0, 50, **F, **M),
        fn("Follow-up: bound, lopsided cuts", "binned_crb", [-0.5, 0.2, 1.8], 0.4, 1.5, 20, **F, **M),
    ]
    for i in range(3):
        k = rng.randint(2, 7)
        cuts = sorted(rng.sample([x / 10 for x in range(-30, 31)], k))
        mu, sig = round(rng.uniform(-1.5, 1.5), 3), round(rng.uniform(0.5, 2), 3)
        t.append(fn(f"Follow-up: matrix, hidden #{i + 1}", "binned_information_matrix", cuts, mu, sig, hidden=True, **F, **M))
        t.append(fn(f"Follow-up: bound, hidden #{i + 1}", "binned_crb", cuts, mu, sig, rng.randint(1, 1000),
                    hidden=True, **F, **M))
    return t
