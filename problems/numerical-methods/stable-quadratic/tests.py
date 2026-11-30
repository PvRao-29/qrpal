import random
from engine.spec import fn

T = {"rtol": 1e-12, "atol": 0.0}


def _q(name, a, b, c, **kw):
    return fn(name, "quadratic_roots", a, b, c, **T, **kw)


def tests():
    rng = random.Random(505)
    t = [
        _q("Two integer roots", 1.0, -3.0, 2.0, expected=[1.0, 2.0]),
        _q("No real roots", 1.0, 0.0, 1.0, expected=[]),
        _q("A double root", 1.0, -6.0, 9.0, expected=[3.0, 3.0]),
        _q("Golden ratio", 1.0, -1.0, -1.0, expected=[-0.6180339887498949, 1.618033988749895]),
        _q("Not a quadratic", 0.0, 2.0, -4.0, expected=[2.0]),
        _q("Not an equation", 0.0, 0.0, 5.0, expected=None),
        _q("Zero constant term", 3.0, 6.0, 0.0, expected=[-2.0, 0.0]),
        # x^2 + 1e8 x + 1: the roots are -1e8 + 1e-8 - ... and -1e-8 - 1e-24 - ...; the textbook formula
        # returns -7.45e-9 for the small one
        _q("Small root by cancellation", 1.0, 1e8, 1.0, expected=[-1e8 + 1e-8, -1e-8 - 1e-24]),
        _q("b squared overflows", 1.0, 1e200, 1.0, expected=[-1e200, -1e-200]),
    ]
    for i in range(3):     # b^2 >> 4ac: the textbook formula loses 6 to 14 digits of the small root
        a = round(rng.uniform(0.5, 5), 3) * rng.choice([1, -1])
        b = round(rng.uniform(1, 9), 3) * 10 ** rng.randint(4, 7) * rng.choice([1, -1])
        c = round(rng.uniform(0.5, 5), 3) * rng.choice([1, -1])
        t.append(_q(f"Hidden: lopsided roots #{i + 1}", a, b, c, hidden=True))
    for i in range(2):
        a, b, c = (round(rng.uniform(-10, 10), 4) for _ in range(3))
        t.append(_q(f"Hidden: ordinary coefficients #{i + 1}", a, b, c, hidden=True))
    t += [
        _q("Hidden: huge b, tiny a and c", 1e-150, 3e299, 2e-150, hidden=True),
        _q("Hidden: tiny coefficients", 1e-150, 3e-150, 2e-150, hidden=True),
        _q("Hidden: large a and c of opposite signs", 1e150, 1.0, -1e150, hidden=True),
        _q("Hidden: no real roots, large numbers", 1e150, 1e150, 1e150, hidden=True),
        _q("Hidden: no real roots, huge b", -1e150, 1e-140, -1.5e-150, hidden=True),
        _q("Hidden: negative leading coefficient", -2.0, 3.0, 5.0, hidden=True),
        _q("Hidden: pure square roots", 4.0, 0.0, -9.0, hidden=True),
        _q("Hidden: double root, quarter", 4.0, 4.0, 1.0, hidden=True),
        _q("Hidden: linear, tiny slope", 0.0, 1e-150, 3.0, hidden=True),
        _q("Hidden: two small rates", 1.0, -0.12, 0.0035, hidden=True),
    ]
    return t
