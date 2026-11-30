import random
from engine.spec import fn

T = {"rtol": 1e-9}


def tests():
    rng = random.Random(23)
    t = [
        fn("23 people, 365 days", "prob_shared", 23, 365, expected=0.5072972343239854, **T),
        fn("22 people, 365 days", "prob_shared", 22, 365, expected=0.4756953076625501, **T),
        fn("Two people", "prob_shared", 2, 365, expected=1 / 365, **T),
        fn("One person", "prob_shared", 1, 365, expected=0.0, **T),
        fn("More people than days", "prob_shared", 400, 365, expected=1.0, **T),
        fn("Even odds on 365 days", "min_people", 365, 0.5, expected=23),
        fn("99% on 365 days", "min_people", 365, 0.99, expected=57),
        fn("Certainty needs the pigeonhole", "min_people", 365, 1.0, expected=366),
        fn("Follow-up: 253 others, 365 days", "prob_birthmate", 253, 365, expected=0.500477154036582, tag="Follow-up", **T),
        fn("Follow-up: even odds of a birthmate", "min_people_birthmate", 365, 0.5, expected=253, tag="Follow-up"),
        fn("Follow-up: 99% for a birthmate", "min_people_birthmate", 365, 0.99, expected=1679, tag="Follow-up"),
        fn("Follow-up: a birthmate is never certain", "min_people_birthmate", 365, 1.0, expected=None, tag="Follow-up"),
    ]
    for i in range(2):
        d = rng.randint(50, 20000)
        t.append(fn(f"Random n and d #{i + 1}", "prob_shared", rng.randint(5, int(3 * d ** 0.5)), d, hidden=True, **T))
    for i in range(2):
        t.append(fn(f"Random d and q #{i + 1}", "min_people", rng.randint(30, 50000), round(rng.uniform(0.3, 0.98), 3), hidden=True))
    t.append(fn("Certainty, hidden", "min_people", 88, 1.0, hidden=True))
    d = rng.randint(50, 20000)
    t.append(fn("Follow-up: random n and d", "prob_birthmate", rng.randint(d // 10, 3 * d), d, tag="Follow-up", hidden=True, **T))
    for i in range(2):
        t.append(fn(f"Follow-up: random d and q #{i + 1}", "min_people_birthmate", rng.randint(30, 3000), round(rng.uniform(0.5, 0.98), 3), tag="Follow-up", hidden=True))
    return t
