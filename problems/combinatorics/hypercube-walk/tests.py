import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
F = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-12}


def tests():
    rng = random.Random(1518)
    t = [
        fn("A segment", "hitting_time", 1, 1, expected=1.0, **T),
        fn("The square, opposite corner", "hitting_time", 2, 2, expected=4.0, **T),
        fn("The cube, opposite corner", "hitting_time", 3, 3, expected=10.0, **T),
        fn("The cube, a neighbour", "hitting_time", 3, 1, expected=7.0, **T),
        fn("Already there", "hitting_time", 5, 0, expected=0.0, **T),
        fn("Ten dimensions, opposite corner", "hitting_time", 10, 10, **T),
        fn("Escape on the square", "escape_prob", 2, expected=0.5, **T),
        fn("Escape on the cube", "escape_prob", 3, expected=0.4, **T),
        fn("Escape on a segment", "escape_prob", 1, expected=1.0, **T),
        fn("Escape, four dimensions", "escape_prob", 4, expected=1 / (1 + 1 / 3 + 1 / 3 + 1), **T),
    ]
    for i in range(3):
        d = rng.randint(10, 300)
        t.append(fn(f"Random hitting time #{i + 1}", "hitting_time", d, rng.randint(1, d), hidden=True, **T))
    t.append(fn("1000 dimensions, opposite corner", "hitting_time", 1000, 1000, hidden=True, **T))
    t.append(fn("1000 dimensions, a neighbour", "hitting_time", 1000, 1, hidden=True, **T))
    t.append(fn("Escape, random d", "escape_prob", rng.randint(10, 400), hidden=True, **T))
    t.append(fn("Escape, 10^5 dimensions", "escape_prob", 10 ** 5, hidden=True, **T))
    t += [
        fn("Follow-up: two switches", "ehrenfest_absorb", 2, 1, expected=1.0, **F),
        fn("Follow-up: four switches from the middle", "ehrenfest_absorb", 4, 2, expected=8.0, **F),
        fn("Follow-up: already absorbed", "ehrenfest_absorb", 6, 6, expected=0.0, **F),
        fn("Follow-up: one switch", "ehrenfest_absorb", 1, 0, expected=0.0, **F),
        fn("Follow-up: ten switches", "ehrenfest_absorb", 10, 3, **F),
        fn("Follow-up: random", "ehrenfest_absorb", rng.randint(20, 200), rng.randint(1, 19), hidden=True, **F),
        fn("Follow-up: 1000 switches from the middle", "ehrenfest_absorb", 1000, 500, hidden=True, **F),
        fn("Follow-up: 1000 switches near an end", "ehrenfest_absorb", 1000, 2, hidden=True, **F),
    ]
    return t
