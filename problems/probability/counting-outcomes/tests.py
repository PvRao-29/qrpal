import random
from engine.spec import fn

T = {"rtol": 1e-9}


def _events(rng, n_points):
    """Three random events in a space of n_points equally likely points, so the inputs are consistent."""
    return [set(i for i in range(n_points) if rng.random() < q) for q in (0.5, 0.4, 0.3)]


def tests():
    rng = random.Random(101)
    t = [
        fn("Seven on two d6", "prob_sum", 6, 7, expected=1 / 6, **T),
        fn("Four on two d6", "prob_sum", 6, 4, expected=3 / 36, **T),
        fn("A total that cannot happen", "prob_sum", 6, 13, expected=0.0, **T),
        fn("At least one six in four rolls", "prob_at_least_one", 1 / 6, 4, expected=671 / 1296, **T),
        fn("At least one head in three flips", "prob_at_least_one", 0.5, 3, expected=0.875, **T),
        fn("No trials at all", "prob_at_least_one", 0.3, 0, expected=0.0, **T),
        fn("Certain success", "prob_at_least_one", 1.0, 5, expected=1.0, **T),
        # 1 - (1 - p)^n cancels for tiny p: in floats it keeps only about 4 digits here. Pinned exactly.
        fn("A one-in-a-trillion chance, three tries", "prob_at_least_one", 1e-12, 3, expected=2.999999999997e-12, hidden=True, **T),
        fn("Follow-up: a heart or a king", "prob_union", 13 / 52, 4 / 52, 1 / 52, expected=16 / 52, tag="Follow-up", **T),
        fn("Follow-up: disjoint events just add", "prob_union", 0.2, 0.5, 0.0, expected=0.7, tag="Follow-up", **T),
        fn("Follow-up: divisible by 2, 3 or 5", "prob_union3", [15 / 30, 10 / 30, 6 / 30], [5 / 30, 3 / 30, 2 / 30], 1 / 30,
           expected=22 / 30, tag="Follow-up", **T),
        fn("Follow-up: rain at the weekend", "prob_neither_bounds", 0.4, 0.7, expected=[0.0, 0.3], tag="Follow-up", **T),
        fn("Follow-up: two unlikely events", "prob_neither_bounds", 0.2, 0.3, expected=[0.5, 0.7], tag="Follow-up", **T),
    ]
    for i in range(2):
        s = rng.randint(3, 1000)
        t.append(fn(f"Random dice #{i + 1}", "prob_sum", s, rng.randint(2, 2 * s), hidden=True, **T))
    for i in range(2):
        t.append(fn(f"Random p and n #{i + 1}", "prob_at_least_one", round(rng.uniform(0.005, 0.08), 3), rng.randint(2, 40), hidden=True, **T))
    n_points = 40
    a, b, c = _events(rng, n_points)
    t.append(fn("Follow-up: random pair of events", "prob_union", len(a) / n_points, len(b) / n_points, len(a & b) / n_points,
                tag="Follow-up", hidden=True, **T))
    a, b, c = _events(rng, n_points)
    t.append(fn("Follow-up: random triple of events", "prob_union3",
                [len(a) / n_points, len(b) / n_points, len(c) / n_points],
                [len(a & b) / n_points, len(a & c) / n_points, len(b & c) / n_points],
                len(a & b & c) / n_points, tag="Follow-up", hidden=True, **T))
    t.append(fn("Follow-up: bounds, likely events", "prob_neither_bounds", round(rng.uniform(0.55, 0.9), 2), round(rng.uniform(0.55, 0.9), 2),
                tag="Follow-up", hidden=True, **T))
    t.append(fn("Follow-up: bounds, unlikely events", "prob_neither_bounds", round(rng.uniform(0.05, 0.4), 2), round(rng.uniform(0.05, 0.4), 2),
                tag="Follow-up", hidden=True, **T))
    return t
