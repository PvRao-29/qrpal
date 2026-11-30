import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}


def _typical_n(d, m):
    """Roughly where the probability passes one half: C(n, m) / d^(m-1) ~ ln 2."""
    return (math.factorial(m) * math.log(2) * d ** (m - 1)) ** (1 / m)


def tests():
    rng = random.Random(3134)
    t = [
        fn("Pairs: 23 people", "prob_multi_birthday", 23, 365, 2, expected=0.5072972343239854, **T),
        fn("Triples: 88 people", "prob_multi_birthday", 88, 365, 3, expected=0.5110651106247305, **T),
        fn("Triples: 87 people fall just short", "prob_multi_birthday", 87, 365, 3, expected=0.49945485063140066, **T),
        fn("Three people, all on one day", "prob_multi_birthday", 3, 365, 3, expected=1 / 365 ** 2, **T),
        fn("Two days, four people", "prob_multi_birthday", 4, 2, 3, expected=0.625, **T),
        fn("Pigeonhole", "prob_multi_birthday", 5, 2, 3, expected=1.0, **T),
        fn("Fewer than m people", "prob_multi_birthday", 2, 365, 3, expected=0.0, **T),
        fn("Four on one day: 187 people", "prob_multi_birthday", 187, 365, 4, expected=0.5026853731889762, **T),
        fn("Follow-up: pairs at even odds", "min_people_multi", 365, 2, 0.5, expected=23, tag="Follow-up"),
        fn("Follow-up: triples at even odds", "min_people_multi", 365, 3, 0.5, expected=88, tag="Follow-up"),
        fn("Follow-up: four on a day at even odds", "min_people_multi", 365, 4, 0.5, expected=187, tag="Follow-up"),
        fn("Follow-up: certainty is the pigeonhole", "min_people_multi", 7, 3, 1.0, expected=15, tag="Follow-up"),
    ]
    for m in (2, 3, 4):
        d = rng.randint(50, 365)
        n = max(m, round(_typical_n(d, m) * rng.uniform(0.6, 1.3)))
        t.append(fn(f"Random n and d, m = {m}", "prob_multi_birthday", n, d, m, hidden=True, **T))
    t.append(fn("More people than days", "prob_multi_birthday", 50, 30, 4, hidden=True, **T))
    t.append(fn("Five on one day", "prob_multi_birthday", 313, 365, 5, hidden=True, **T))
    for i in range(2):
        t.append(fn(f"Follow-up: random d, m and q #{i + 1}", "min_people_multi", rng.randint(40, 300), rng.randint(3, 4),
                    round(rng.uniform(0.3, 0.95), 3), tag="Follow-up", hidden=True))
    t.append(fn("Follow-up: five on a day at even odds", "min_people_multi", 365, 5, 0.5, tag="Follow-up", hidden=True))
    return t
