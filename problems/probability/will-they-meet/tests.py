import random
from engine.spec import fn

T = {"rtol": 1e-9}


def tests():
    rng = random.Random(24)
    t = [
        fn("Both wait 15 minutes", "meeting_probability", 0.25, 0.25, expected=7 / 16, **T),
        fn("Both wait half an hour", "meeting_probability", 0.5, 0.5, expected=0.75, **T),
        fn("Both wait 10 minutes", "meeting_probability", 1 / 6, 1 / 6, expected=11 / 36, **T),
        fn("15 minutes and 30 minutes", "meeting_probability", 0.25, 0.5, expected=19 / 32, **T),
        fn("Nobody waits", "meeting_probability", 0.0, 0.0, expected=0.0, **T),
        fn("Both wait the whole hour", "meeting_probability", 1.0, 1.0, expected=1.0, **T),
        fn("Only A waits, for the whole hour", "meeting_probability", 1.0, 0.0, expected=0.5, **T),
        fn("Follow-up: triangle", "polygon_probability", 3, expected=0.25, tag="Follow-up", **T),
        fn("Follow-up: quadrilateral", "polygon_probability", 4, expected=0.5, tag="Follow-up", **T),
        fn("Follow-up: two pieces never close up", "polygon_probability", 2, expected=0.0, tag="Follow-up", **T),
        fn("Follow-up: ten pieces", "polygon_probability", 10, expected=251 / 256, tag="Follow-up", **T),
    ]
    for i in range(4):
        t.append(fn(f"Random waits #{i + 1}", "meeting_probability", round(rng.uniform(0.02, 0.98), 3), round(rng.uniform(0.02, 0.98), 3), hidden=True, **T))
    t.append(fn("One very patient, one not", "meeting_probability", 0.95, 0.05, hidden=True, **T))
    for i, n in enumerate(sorted(rng.sample(range(5, 16), 3))):
        t.append(fn(f"Follow-up: random n #{i + 1}", "polygon_probability", n, tag="Follow-up", hidden=True, **T))
    return t
