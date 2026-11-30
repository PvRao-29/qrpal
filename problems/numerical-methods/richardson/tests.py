import math
import random
from engine.spec import fn

T = {"rtol": 1e-12, "atol": 1e-15}
D = {"rtol": 1e-10, "atol": 0.0}


def _poly_estimates(coeffs, powers, ratio, n, h=1.0):
    """A(h) = sum c_k h^(power_k) at h, h/r, ..., exactly representable inputs for a pinned answer."""
    return [sum(c * (h / ratio ** i) ** e for c, e in zip(coeffs, powers)) for i in range(n)]


def tests():
    rng = random.Random(507)
    t = [
        fn("One estimate", "richardson", [3.0], 2.0, 2, 2, expected=3.0, **T),
        fn("Nothing to extrapolate", "richardson", [], 2.0, 2, 2, expected=None),
        # A(h) = 1 + h^2 at h = 1, 1/2: (4 * 1.25 - 2) / 3 = 1
        fn("Two estimates, even powers", "richardson", [2.0, 1.25], 2.0, 2, 2, expected=1.0, **T),
        # 1 + 2h^2 + 3h^4 is removed completely by three levels
        fn("A polynomial error is removed exactly", "richardson", _poly_estimates([1, 2, 3], [0, 2, 4], 2, 3), 2.0, 2, 2,
           expected=1.0, **T),
        # forward-difference-like errors: 5 + h + h^2 + h^3, ratio 3
        fn("All powers, ratio 3", "richardson", _poly_estimates([5, 1, 1, 1], [0, 1, 2, 3], 3, 4), 3.0, 1, 1,
           expected=5.0, **T),
        # Archimedes: n sin(pi/n) for hexagon, 12-, 24- and 48-gons; the error has powers h^2, h^4, ... of h = 1/n
        fn("Archimedes' polygons", "richardson", [n * math.sin(math.pi / n) for n in (6, 12, 24, 48)], 2.0, 2, 2, **T),
        fn("Derivative of exp at 0, coarse step", "extrapolated_derivative", "exp", 0.0, 0.5, 5, expected=1.0, **D),
        fn("Derivative of sin at 1, four levels", "extrapolated_derivative", "sin", 1.0, 0.1, 4, expected=math.cos(1.0), **D),
        fn("One level is a plain central difference", "extrapolated_derivative", "exp", 0.0, 0.5, 1,
           expected=math.sinh(0.5) / 0.5, **D),
    ]
    for i in range(3):
        n = rng.randint(3, 6)
        p, q = rng.choice([(1, 1), (2, 2), (2, 1), (4, 2)])
        r = rng.choice([2.0, 3.0, 1.5])
        base = rng.uniform(-3, 3)
        cs = [base] + [rng.uniform(-2, 2) for _ in range(6)]
        pw = [0] + [p + k * q for k in range(6)]
        est = _poly_estimates(cs, pw, r, n, h=rng.uniform(0.05, 0.5))
        t.append(fn(f"Hidden: random expansion #{i + 1}", "richardson", est, r, p, q, hidden=True, **T))
    t += [
        fn("Hidden: Archimedes, five polygons", "richardson", [n * math.tan(math.pi / n) for n in (4, 8, 16, 32, 64)],
           2.0, 2, 2, hidden=True, **T),
        fn("Hidden: wrong order assumed", "richardson", _poly_estimates([1, 2, 3], [0, 2, 4], 2, 3), 2.0, 1, 1,
           hidden=True, **T),
        fn("Hidden: exp far from 0", "extrapolated_derivative", "exp", 12.0, 0.25, 6, hidden=True, **D),
        fn("Hidden: log near zero", "extrapolated_derivative", "log", 1e-3, 1e-4, 6, hidden=True, **D),
        fn("Hidden: atan", "extrapolated_derivative", "atan", -2.0, 0.3, 5, hidden=True, **D),
        fn("Hidden: sqrt, many levels", "extrapolated_derivative", "sqrt", 3.0, 0.5, 8, hidden=True, **D),
        fn("Hidden: random sin", "extrapolated_derivative", "sin", round(rng.uniform(-3, 3), 3), 0.2, 4, hidden=True, **D),
        fn("Hidden: cosh, two levels", "extrapolated_derivative", "cosh", 0.7, 0.1, 2, hidden=True, **D),
    ]
    return t
