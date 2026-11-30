import math
import random
from engine.spec import fn

P = {"rtol": 1e-12, "atol": 0.0}
D = {"rtol": 1e-9, "atol": 0.0}

D3 = {
    "exp": math.exp,
    "log": lambda x: 2 / x ** 3,
    "sqrt": lambda x: 0.375 * x ** -2.5,
    "sin": lambda x: abs(math.cos(x)),
    "atan": lambda x: abs(6 * x * x - 2) / (1 + x * x) ** 3,
}


def _d(name, f, x, **kw):
    return fn(name, "central_derivative", f, x, D3[f](x), **D, **kw)


def tests():
    rng = random.Random(506)
    t = [
        # forward: h* = 2 sqrt(1e-16) = 2e-8, E* = 2 sqrt(1e-16) = 2e-8
        fn("Forward, unit scales", "fd_step", "forward", 1.0, 1.0, 1e-16, expected=[2e-8, 2e-8], **P),
        # central: h*^3 = 3e-15 / 3 = 1e-15, E* = 1.5e-15 / 1e-5 = 1.5e-10
        fn("Central, unit scales", "fd_step", "central", 1.0, 3.0, 1e-15, expected=[1e-5, 1.5e-10], **P),
        fn("Forward, curved function", "fd_step", "forward", 2.0, 50.0, 2.0 ** -53, **P),
        fn("Central, double precision", "fd_step", "central", 1.0, 1.0, 2.0 ** -53, **P),
        _d("exp at 0", "exp", 0.0, expected=1.0),
        _d("log near zero", "log", 0.001, expected=1000.0),
        _d("sqrt of 2", "sqrt", 2.0, expected=0.5 / math.sqrt(2.0)),
        _d("sin at 1", "sin", 1.0, expected=math.cos(1.0)),
    ]
    for i in range(3):
        m = rng.choice(["forward", "central"])
        t.append(fn(f"Hidden: random scales #{i + 1}", "fd_step", m, 10 ** rng.uniform(-5, 5), 10 ** rng.uniform(-5, 5),
                    10 ** rng.uniform(-17, -6), hidden=True, **P))
    t += [
        fn("Hidden: extreme scales, forward", "fd_step", "forward", 1e-300, 1e300, 1e-16, hidden=True, **P),
        fn("Hidden: extreme scales, central", "fd_step", "central", 1e300, 1e-300, 1e-20, hidden=True, **P),
        _d("Hidden: exp at 20", "exp", 20.0, hidden=True),
        _d("Hidden: exp at -30", "exp", -30.0, hidden=True),
        _d("Hidden: log far out", "log", 5e5, hidden=True),
        _d("Hidden: log very close to zero", "log", 2e-6, hidden=True),
        _d("Hidden: sqrt near zero", "sqrt", 1e-4, hidden=True),
        _d("Hidden: sqrt of a million", "sqrt", 1e6, hidden=True),
        _d("Hidden: sin of 1000", "sin", 1000.0, hidden=True),
        _d("Hidden: atan at 3", "atan", 3.0, hidden=True),
        _d("Hidden: atan of a negative number", "atan", -0.2, hidden=True),
        _d("Hidden: random exp", "exp", round(rng.uniform(-10, 10), 3), hidden=True),
        _d("Hidden: random sin", "sin", round(rng.uniform(2, 3), 3), hidden=True),
    ]
    return t
