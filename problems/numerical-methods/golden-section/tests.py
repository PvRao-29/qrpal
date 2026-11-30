import math
import random
from engine.spec import fn

B = {"rtol": 1e-9, "atol": 1e-12}
M = {"rtol": 1e-12, "atol": 1e-12}
F = {"tag": "Follow-up"}
G = (math.sqrt(5) - 1) / 2


def _expand(roots_of_derivative_shape, c0):
    """Coefficients of c0 + integral of prod (x - r): a polynomial whose stationary points are the given r."""
    d = [1.0]
    for r in roots_of_derivative_shape:
        d = [p - r * q for p, q in zip(d + [0.0], [0.0] + d)]
    deg = len(d)
    return [c / (deg - i) for i, c in enumerate(d)] + [c0]


def tests():
    rng = random.Random(510)
    t = [
        # x^2 on [-1, 1]: c = 2 - sqrt 5 and d = sqrt 5 - 2 tie, so the rule keeps [c, b]
        fn("A tie on the first step", "golden_bracket", [1, 0, 0], -1.0, 1.0, 1, expected=[2 - math.sqrt(5), 1.0], **B),
        fn("No steps", "golden_bracket", [1, 0, 0], -1.0, 1.0, 0, expected=[-1.0, 1.0], **B),
        # (x - 0.7)^2 + 3 on [0, 2]: c = 0.764, d = 1.236, f(c) < f(d) keeps [0, d]
        fn("One step towards 0.7", "golden_bracket", [1, -1.4, 3.49], 0.0, 2.0, 1, expected=[0.0, 2 * G], **B),
        fn("Twenty steps towards 0.7", "golden_bracket", [1, -1.4, 3.49], 0.0, 2.0, 20, **B),
        fn("A cubic with a local minimum", "golden_bracket", [1, 0, -3, 1], 0.0, 3.0, 12, **B),
        fn("A million to one", "golden_iterations", 1.0, 1e-6, expected=29),
        fn("Already narrow enough", "golden_iterations", 2.0, 2.0, expected=0),
        fn("One step is enough", "golden_iterations", 1.0, 0.7, expected=1),
    ]
    for i in range(3):
        x0 = round(rng.uniform(-2, 2), 3)
        others = [round(x0 + rng.choice([-1, 1]) * rng.uniform(3, 5), 3) for _ in range(rng.choice([0, 2]))]
        coeffs = _expand([x0] + others, round(rng.uniform(-5, 5), 2))
        if others and coeffs[0] < 0:
            coeffs = [-c for c in coeffs]
        a = round(x0 - rng.uniform(0.5, 1.5), 3)
        t.append(fn(f"Hidden: random unimodal #{i + 1}", "golden_bracket", coeffs, a, round(x0 + rng.uniform(0.5, 1.5), 3),
                    rng.randint(5, 30), hidden=True, **B))
    t.append(fn("Hidden: a quartic well", "golden_bracket", [1, 0, -2, 0.5, 0], 0.2, 2.5, 25, hidden=True, **B))
    t.append(fn("Hidden: steep and shallow sides", "golden_bracket", [1, 0, 0, 0, 0, 0, -6, 0], 0.0, 2.0, 18, hidden=True, **B))
    for i in range(3):
        w = 10 ** rng.uniform(-3, 3)
        t.append(fn(f"Hidden: random width and tolerance #{i + 1}", "golden_iterations", w, w * 10 ** rng.uniform(-12, -1), hidden=True))
    t.append(fn("Hidden: machine precision", "golden_iterations", 1.0, 2.0 ** -52, hidden=True))

    t += [
        fn("Follow-up: 0.7 to twelve digits", "precise_minimiser", [1, -1.4, 3.49], 0.0, 2.0, expected=0.7, **M, **F),
        fn("Follow-up: a quartic", "precise_minimiser", [1, 0, -2, 0, 0], 0.1, 3.0, expected=1.0, **M, **F),
        # x^3 - 3x + 1 has its local minimum at x = 1
        fn("Follow-up: the cubic's local minimum", "precise_minimiser", [1, 0, -3, 1], 0.0, 3.0, expected=1.0, **M, **F),
        fn("Follow-up: hidden large constant", "precise_minimiser", [1, -2 * 0.123456, 0.123456 ** 2 + 1e6], -1.0, 1.0,
           hidden=True, **M, **F),
        fn("Follow-up: hidden off-centre parabola", "precise_minimiser", _expand([0.31], 2.0), 0.0, 1.0, hidden=True, **M, **F),
        fn("Follow-up: hidden sixth power", "precise_minimiser", [1, 0, 0, 0, 0, 0, -6, 0], 0.0, 2.0, hidden=True, **M, **F),
    ]
    for i in range(2):
        x0 = round(rng.uniform(-2, 2), 4)
        coeffs = _expand([x0, x0 + 4, x0 - 4.5], round(rng.uniform(-50, 50), 2))
        t.append(fn(f"Follow-up: hidden random #{i + 1}", "precise_minimiser", coeffs, round(x0 - rng.uniform(0.5, 2), 3),
                    round(x0 + rng.uniform(0.5, 2), 3), hidden=True, **M, **F))
    return t
