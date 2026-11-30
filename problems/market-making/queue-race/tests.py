import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
F = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-12}


def tests():
    rng = random.Random(1654)
    t = [
        fn("First in line, one share offered", "fill_probability", 0, 1, 0.5, expected=0.5, **T),
        fn("First in line, three offered", "fill_probability", 0, 3, 0.5, expected=0.875, **T),
        fn("Two against three", "fill_probability", 1, 3, 0.5, expected=11 / 16, **T),
        fn("First in line, biased flow", "fill_probability", 0, 2, 0.3, expected=1 - 0.7 ** 2, **T),
        fn("Nothing ever hits the bid", "fill_probability", 5, 4, 0.0, expected=0.0, **T),
        fn("Everything hits the bid", "fill_probability", 5, 4, 1.0, expected=1.0, **T),
        fn("Last of 200 against 200", "fill_probability", 199, 200, 0.5, expected=0.5, **T),
    ]
    for i in range(3):
        t.append(fn(f"Random race #{i + 1}", "fill_probability", rng.randint(0, 40), rng.randint(1, 40), round(rng.uniform(0.2, 0.8), 3), hidden=True, **T))
    t.append(fn("Long queues", "fill_probability", 150, 120, 0.55, hidden=True, **T))
    t.append(fn("Deep in the queue, thin offer", "fill_probability", 30, 6, 0.45, hidden=True, **T))
    t += [
        fn("One event settles it", "expected_events", 0, 1, 0.3, expected=1.0, **F),
        fn("Two against two", "expected_events", 1, 2, 0.5, expected=2.5, **F),
        fn("Only bid events", "expected_events", 4, 7, 1.0, expected=5.0, **F),
        fn("Only ask events", "expected_events", 4, 7, 0.0, expected=7.0, **F),
    ]
    for i in range(3):
        t.append(fn(f"Random duration #{i + 1}", "expected_events", rng.randint(0, 40), rng.randint(1, 40), round(rng.uniform(0.2, 0.8), 3), hidden=True, **F))
    t.append(fn("Long queues: duration", "expected_events", 150, 120, 0.55, hidden=True, **F))
    return t
