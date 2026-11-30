import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
F = {"tag": "Follow-up"}


def _runge(n):
    xs = [-1 + 2 * i / (n - 1) for i in range(n)]
    return xs, [1 / (1 + 25 * x * x) for x in xs]


def _random_knots(rng, n, lo=0.0, span=10.0):
    xs = sorted(rng.sample(range(1, 100000), n - 1))
    xs = [lo] + [lo + span * k / 100000 for k in xs]
    return [round(x, 6) for x in xs]


def tests():
    rng = random.Random(508)
    rx, ry = _runge(11)
    t = [
        fn("Two points: a straight line", "natural_spline", [0.0, 1.0], [1.0, 3.0], [0.25, 1.0], expected=[1.5, 3.0], **T),
        # M_1 = -3 from 4 M_1 = 6 (-1 - 1); S(0.5) = -3 (1/8) / 6 + 1.5 (1/2)
        fn("A tent", "natural_spline", [0.0, 1.0, 2.0], [0.0, 1.0, 0.0], [0.5, 1.0, 1.5], expected=[0.6875, 1.0, 0.6875], **T),
        fn("Linear data stays linear", "natural_spline", [0.0, 0.5, 2.0, 3.5, 4.0], [1.0, 2.0, 5.0, 8.0, 9.0],
           [0.1, 1.0, 3.9], expected=[1.2, 3.0, 8.8], **T),
        fn("Outside the knots", "natural_spline", [0.0, 1.0, 2.0], [0.0, 1.0, 0.0], [-0.5, 2.5], expected=[None, None]),
        fn("A parabola is not reproduced", "natural_spline", [0.0, 1.0, 2.0, 3.0], [0.0, 1.0, 4.0, 9.0], [0.5, 1.5, 2.5], **T),
        fn("Runge's function, 11 knots", "natural_spline", rx, ry, [-0.95, -0.5, 0.05, 0.95], **T),
    ]
    for i in range(3):
        n = rng.randint(4, 30)
        xs = _random_knots(rng, n, lo=round(rng.uniform(-5, 5), 2))
        ys = [round(rng.uniform(-10, 10), 4) for _ in xs]
        qs = [rng.uniform(xs[0] - 0.5, xs[-1] + 0.5) for _ in range(15)] + [xs[0], xs[-1], xs[n // 2]]
        t.append(fn(f"Hidden: uneven knots #{i + 1}", "natural_spline", xs, ys, qs, hidden=True, **T))
    xs = _random_knots(rng, 120, span=50.0)
    t.append(fn("Hidden: 120 knots", "natural_spline", xs, [round(rng.gauss(0, 1), 4) for _ in xs],
                [rng.uniform(0, 50) for _ in range(200)], hidden=True, **T))
    t.append(fn("Hidden: yield curve", "natural_spline", [0.25, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0],
                [0.0525, 0.0531, 0.0518, 0.0482, 0.0441, 0.0437, 0.0452], [0.75, 3.0, 7.0, 20.0, 30.0], hidden=True, **T))
    t.append(fn("Hidden: clustered knots", "natural_spline", [0.0, 1e-3, 2e-3, 1.0, 2.0], [0.0, 1e-3, 3e-3, 1.0, 0.5],
                [0.0005, 0.5, 1.7], hidden=True, **T))
    t.append(fn("Hidden: Runge with 21 knots", "natural_spline", *_runge(21), [-0.975, -0.6, 0.31, 0.99], hidden=True, **T))

    t += [
        fn("Follow-up: the tent's area", "spline_integral", [0.0, 1.0, 2.0], [0.0, 1.0, 0.0], expected=1.25, **T, **F),
        fn("Follow-up: a straight line", "spline_integral", [1.0, 3.0], [2.0, 4.0], expected=6.0, **T, **F),
        fn("Follow-up: parabola data", "spline_integral", [0.0, 1.0, 2.0, 3.0], [0.0, 1.0, 4.0, 9.0], **T, **F),
    ]
    for i in range(2):
        n = rng.randint(5, 40)
        xs = _random_knots(rng, n, lo=round(rng.uniform(-5, 5), 2))
        t.append(fn(f"Follow-up: hidden uneven knots #{i + 1}", "spline_integral", xs,
                    [round(rng.uniform(-10, 10), 4) for _ in xs], hidden=True, **T, **F))
    t.append(fn("Follow-up: hidden Runge", "spline_integral", *_runge(15), hidden=True, **T, **F))
    return t
