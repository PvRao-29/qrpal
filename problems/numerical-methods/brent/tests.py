import math
import random
from engine.spec import fn

I = {"rtol": 1e-9, "atol": 1e-12}
R = {"rtol": 1e-12, "atol": 1e-10}
F = {"tag": "Follow-up"}


def _roots(rs, lead=1.0):
    c = [lead]
    for r in rs:
        c = [p - r * q for p, q in zip(c + [0], [0] + c)]
    return c


def _br(name, coeffs, lo, hi, tol, **kw):
    return fn(name, "brent_root", coeffs, lo, hi, tol, rtol=1e-12, atol=tol, **kw)


def tests():
    rng = random.Random(509)
    t = [
        # x(y) through (-1, 1), (1, 2), (4, 3): 4/10 + 8/6 - 3/15 = 23/15
        fn("Inverse quadratic step", "iqi_step", 1.0, -1.0, 2.0, 1.0, 3.0, 4.0, expected=23 / 15, **I),
        # three points on the line x = y + 2: the quadratic is that line, so the step lands on 2
        fn("Collinear points", "iqi_step", 1.0, -1.0, 3.0, 1.0, 4.0, 2.0, expected=2.0, **I),
        fn("Two equal function values", "iqi_step", 1.0, 2.0, 2.0, 2.0, 3.0, -1.0, expected=None),
        _br("sqrt 2", [1, 0, -2], 0.0, 2.0, 1e-12, expected=math.sqrt(2)),
        _br("Newton's cubic", [1, 0, -2, -5], 2.0, 3.0, 1e-12, expected=2.0945514815423265),
        _br("Root at an end of the bracket", [1, -3, 2], 1.0, 1.5, 1e-9, expected=1.0),
        fn("No sign change", "brent_root", [1, 0, 1], -1.0, 1.0, 1e-9, expected=None),
        # (x - 0.5)(x - 4)(x + 2): the secant method from the two ends jumps to the root at 4
        _br("The secant method escapes", _roots([0.5, 4, -2]), 0.1, 3.9, 1e-10, expected=0.5),
    ]
    t += [
        _br("Hidden: x^6 = 1e-3", [1, 0, 0, 0, 0, 0, -1e-3], 0.0, 1.0, 1e-12, hidden=True),
        _br("Hidden: x^10 = 1e-6", [1] + [0] * 9 + [-1e-6], 0.0, 1.0, 1e-12, hidden=True),
        _br("Hidden: escapes to 3", _roots([1.5, -1, 3]), -0.5, 2.9, 1e-10, hidden=True),
        _br("Hidden: tight cluster", _roots([2.2, 2.5, -3]), 2.0, 2.4, 1e-11, hidden=True),
        _br("Hidden: quartic", _roots([0.1, 0.2, 0.3, 5]), 0.25, 4.0, 1e-12, hidden=True),
        fn("Hidden: two roots, no sign change", "brent_root", _roots([0.9, 1.0, 1.1]), 0.95, 2.0, 1e-9, expected=None, hidden=True),
        _br("Hidden: coarse tolerance", [1, 0, -7], 0.0, 10.0, 1e-3, hidden=True),
    ]
    for i in range(3):
        rs = sorted(round(rng.uniform(-5, 5), 3) for _ in range(rng.randint(2, 5)))
        r = rng.choice(rs)
        gaps = [abs(r - s) for s in rs if s != r] or [1.0]
        w = min(gaps) * 0.9
        t.append(_br(f"Hidden: random polynomial #{i + 1}", _roots(rs, rng.choice([1.0, -2.0, 0.5])),
                     round(r - w * rng.uniform(0.1, 1), 4), round(r + w * rng.uniform(0.1, 1), 4), 1e-11, hidden=True))
    for i in range(2):
        a, fa, b, fb, c, fc = (round(rng.uniform(-5, 5), 3) for _ in range(6))
        t.append(fn(f"Hidden: random interpolation #{i + 1}", "iqi_step", a, fa, b, fb, c, fc, hidden=True, **I))

    t += [
        fn("Follow-up: a 10% bond", "irr", [-100, 10, 10, 110], expected=0.1, **R, **F),
        fn("Follow-up: a hundredfold in one period", "irr", [-1, 100], expected=99.0, **R, **F),
        fn("Follow-up: lose 99% over ten periods", "irr", [-100] + [0] * 9 + [1], expected=0.01 ** 0.1 - 1, **R, **F),
        # 100 - 50 x - 60 x^2 = 0 with x = 1 / (1 + r)
        fn("Follow-up: borrow, then repay", "irr", [100, -50, -60], expected=120 / (-50 + math.sqrt(26500)) - 1, **R, **F),
        fn("Follow-up: a delayed start", "irr", [0, 0, -5, 6], expected=0.2, **R, **F),
        fn("Follow-up: all inflows", "irr", [5, 1, 2], expected=None, **F),
        fn("Follow-up: hidden 30-year mortgage, monthly", "irr", [-250000] + [1500] * 360, hidden=True, **R, **F),
        fn("Follow-up: hidden J-curve fund", "irr", [-10, -20, -15, -5, 5, 15, 30, 40, 25, 10], hidden=True, **R, **F),
        fn("Follow-up: hidden near-total loss", "irr", [-1000, 10, 5], hidden=True, **R, **F),
        fn("Follow-up: hidden zero rate", "irr", [-30, 10, 10, 10], hidden=True, **R, **F),
    ]
    for i in range(2):
        n = rng.randint(3, 40)
        flows = [-round(rng.uniform(50, 150), 2)] + [round(rng.uniform(0, 30), 2) for _ in range(n)]
        t.append(fn(f"Follow-up: hidden random project #{i + 1}", "irr", flows, hidden=True, **R, **F))
    return t
