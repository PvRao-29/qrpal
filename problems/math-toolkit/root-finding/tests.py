import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up"}


def _poly(roots, lead=1):
    """Coefficients (highest degree first) of lead * prod(x - r)."""
    coeffs = [lead]
    for r in roots:
        coeffs = [a - r * b for a, b in zip(coeffs + [0], [0] + coeffs)]
    return coeffs


def _bisect(name, coeffs, lo, hi, tol, **kw):
    """Accepted if within tol of the expected answer."""
    return fn(name, "bisect", coeffs, lo, hi, tol, rtol=1e-12, atol=tol, **kw)


def tests():
    rng = random.Random(107)
    t = [
        fn("No steps", "newton_steps", [1, 0, -2], 1.0, 0, expected=1.0, **T),
        fn("One step towards sqrt 2", "newton_steps", [1, 0, -2], 1.0, 1, expected=1.5, **T),
        fn("Two steps towards sqrt 2", "newton_steps", [1, 0, -2], 1.0, 2, expected=17 / 12, **T),
        fn("Six steps: converged", "newton_steps", [1, 0, -2], 1.0, 6, expected=math.sqrt(2), **T),
        fn("A line takes one step", "newton_steps", [2, -6], 100.0, 1, expected=3.0, **T),
        fn("Flat tangent at the start", "newton_steps", [1, 0, -2], 0.0, 1, expected=None),
        fn("Lands on a flat spot: one step is fine", "newton_steps", [1, 0, 0, 2], 1.0, 1, expected=0.0, **T),
        fn("Lands on a flat spot: the second step fails", "newton_steps", [1, 0, 0, 2], 1.0, 2, expected=None),
        fn("Newton's own cubic, one step", "newton_steps", [1, 0, -2, -5], 2.0, 1, expected=2.1, **T),
        fn("Newton's own cubic, four steps", "newton_steps", [1, 0, -2, -5], 2.0, 4, expected=2.0945514815423265, **T),
        _bisect("Coarse bracket for sqrt 2", [1, 0, -2], 0.0, 2.0, 0.5, expected=1.25),
        _bisect("sqrt 2 to six decimals", [1, 0, -2], 0.0, 2.0, 1e-6, expected=math.sqrt(2)),
        _bisect("Cube root of 5", [1, 0, 0, -5], 1.0, 2.0, 1e-9, expected=5 ** (1 / 3)),
        _bisect("A decreasing function", [-1, 0, 2], 0.0, 2.0, 1e-8, expected=math.sqrt(2)),
        fn("No sign change: no real root", "bisect", [1, 0, 1], -1.0, 1.0, 1e-6, expected=None),
        fn("No sign change: root outside the bracket", "bisect", [1, 0, -2], 2.0, 3.0, 1e-6, expected=None),
    ]
    # hidden Newton runs start to the right of the largest root, where the iteration is monotone and stable
    for i in range(4):
        roots = rng.sample(range(-4, 5), rng.choice([3, 4]))
        coeffs = _poly(roots, rng.choice([1, 2, -1]))
        x0 = max(roots) + round(rng.uniform(0.5, 3.0), 2)
        t.append(fn(f"Random polynomial, Newton #{i + 1}", "newton_steps", coeffs, x0, rng.randint(2, 6), hidden=True, **T))
    t.append(fn("Hidden flat tangent", "newton_steps", [1, -3, 0, 1], 2.0, 3, hidden=True))
    for i in range(4):
        roots = rng.sample(range(-4, 5), rng.choice([3, 4]))
        coeffs = _poly(roots, rng.choice([1, 2, -1]))
        r = rng.choice(roots)
        lo = r - round(rng.uniform(0.11, 0.89), 2)
        hi = r + round(rng.uniform(0.11, 0.89), 2)
        t.append(_bisect(f"Random polynomial, bisection #{i + 1}", coeffs, lo, hi, rng.choice([1e-3, 1e-6, 1e-9]),
                         hidden=True))
    t.append(fn("Hidden bracket without a sign change", "bisect", [1, -5, 6], 2.25, 2.75, 1e-6, hidden=True))

    t += [
        fn("Follow-up: no steps", "newton_sqrt", 2, 0, expected=2.0, **T, **F),
        fn("Follow-up: one step", "newton_sqrt", 2, 1, expected=1.5, **T, **F),
        fn("Follow-up: three steps", "newton_sqrt", 2, 3, expected=577 / 408, **T, **F),
        fn("Follow-up: starting below the root", "newton_sqrt", 0.25, 1, expected=0.625, **T, **F),
        fn("Follow-up: already there", "newton_sqrt", 1, 7, expected=1.0, **T, **F),
        fn("Follow-up: a far start only halves", "newton_sqrt", 1e6, 5, **T, **F),
        fn("Follow-up: a far start, converged", "newton_sqrt", 1e6, 20, expected=1000.0, **T, **F),
    ]
    for i in range(3):
        t.append(fn(f"Follow-up: random a and steps #{i + 1}", "newton_sqrt", round(rng.uniform(0.05, 500), 2),
                    rng.randint(1, 6), hidden=True, **T, **F))
    t.append(fn("Follow-up: small a", "newton_sqrt", 0.0004, 4, hidden=True, **T, **F))
    return t
