import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
P2 = {"tag": "Part 2", "rtol": 1e-9, "atol": 1e-12}


def tests():
    rng = random.Random(3610)
    t = [
        fn("Equal patience", "rubinstein", 0.9, 0.9, expected=[10 / 19, 9 / 19], **T),
        fn("Impatient proposer", "rubinstein", 0.5, 0.8, expected=[1 / 3, 2 / 3], **T),
        fn("Responder cannot wait", "rubinstein", 0.7, 0.0, expected=[1.0, 0.0], **T),
        fn("Proposer cannot wait", "rubinstein", 0.0, 0.6, expected=[0.4, 0.6], **T),
        fn("Both very patient", "rubinstein", 0.99999, 0.99999, **T),
        # continuous-time limit: d_i = exp(-r_i h), share -> r2 / (r1 + r2); here r1 = 1, r2 = 3, h = 1e-6
        fn("Patient, unequal rates", "rubinstein", 0.999999000000500, 0.999997000004500, **T),
        fn("Near one, very unequal", "rubinstein", 0.999, 0.9999, **T),
    ]
    for i in range(4):
        t.append(fn(f"Random discount factors #{i + 1}", "rubinstein", round(rng.uniform(0, 0.999), 4),
                    round(rng.uniform(0, 0.999), 4), hidden=True, **T))
    t += [
        fn("Part 2: one round", "finite_bargaining", 0.9, 0.9, 1, expected=[1.0, 0.0], **P2),
        fn("Part 2: two rounds", "finite_bargaining", 0.9, 0.9, 2, expected=[0.1, 0.9], **P2),
        fn("Part 2: three rounds", "finite_bargaining", 0.9, 0.9, 3, expected=[0.91, 0.09], **P2),
        fn("Part 2: no discounting, odd horizon", "finite_bargaining", 1.0, 1.0, 7, expected=[1.0, 0.0], **P2),
        fn("Part 2: no discounting, even horizon", "finite_bargaining", 1.0, 1.0, 8, expected=[0.0, 1.0], **P2),
        # player 2 gives up nothing by waiting, yet player 1 keeps 1/16: the last word is worth something
        fn("Part 2: only player 1 discounts", "finite_bargaining", 0.5, 1.0, 9, expected=[1 / 16, 15 / 16], **P2),
        fn("Part 2: forty rounds", "finite_bargaining", 0.95, 0.8, 40, **P2),
        fn("Part 2: a million rounds, patient", "finite_bargaining", 0.99999, 0.9999, 1000000, **P2),
    ]
    for i in range(4):
        t.append(fn(f"Part 2: random game #{i + 1}", "finite_bargaining", round(rng.uniform(0, 1), 4),
                    round(rng.uniform(0, 1), 4), rng.choice([rng.randint(1, 60), rng.randint(1000, 300000)]), hidden=True, **P2))
    return t
