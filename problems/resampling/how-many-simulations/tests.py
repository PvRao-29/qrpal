import random
from fractions import Fraction
from engine.spec import fn


def _clear(v, target, z):
    """The real bound z^2 V / target^2 (exact, from the float inputs) is at least 0.01 from a whole number."""
    b = Fraction(z) ** 2 * v / Fraction(target) ** 2
    frac = b - (b.numerator // b.denominator)
    return min(frac, 1 - frac) >= Fraction(1, 100) and b <= 10 ** 12


def _p_ok(p, eps, z):
    P = Fraction(p)
    return _clear(P * (1 - P), eps, z)


def _rel_ok(p, rel, z):
    P = Fraction(p)
    return _clear(P * (1 - P), Fraction(rel) * P, z)


def _diff_ok(s1, s2, rho, eps, z):
    a, b, r = Fraction(s1), Fraction(s2), Fraction(rho)
    return _clear(a * a + b * b, eps, z) and _clear(a * a + b * b - 2 * r * a * b, eps, z)


def _draw(rng, make, ok):
    while True:
        args = make()
        if ok(*args):
            return args


def tests():
    rng = random.Random(4602)
    t = [
        fn("Fair coin, exact bound", "sims_needed", 0.5, 0.25, 2.0, expected=16),
        fn("Worked example", "sims_needed", 0.3, 0.01, 1.96, expected=8068),          # 3.8416 * 0.21 / 1e-4 = 8067.36
        fn("Certain event", "sims_needed", 1.0, 0.01, 1.96, expected=1),
        fn("Impossible event", "sims_needed", 0.0, 0.001, 3.0, expected=1),
        fn("Coarse target, one path is enough", "sims_needed", 0.5, 0.5, 1.0, expected=1),   # bound 1 exactly
        fn("One part in a million at the worst p", "sims_needed", 0.5, 3e-6, 2.576),
        fn("Rare event, 10% relative", "sims_needed_relative", 0.001, 0.1, 1.96, expected=383776),  # 3.8416 * 0.999 / 1e-5
        fn("Relative error of nothing", "sims_needed_relative", 0.0, 0.1, 2.0, expected=None),
        fn("Relative error of a sure thing", "sims_needed_relative", 1.0, 0.01, 2.0, expected=1),
        fn("One in a billion, 10% relative", "sims_needed_relative", 3e-9, 0.1, 2.0),
    ]
    for i in range(3):
        a = _draw(rng, lambda: (round(rng.uniform(0.0005, 0.9995), 4), round(rng.uniform(0.0005, 0.05), 4),
                                rng.choice([1.645, 1.96, 2.576, 3.0])), _p_ok)
        t.append(fn(f"Absolute target, hidden #{i + 1}", "sims_needed", *a, hidden=True))
    a = _draw(rng, lambda: (1 - round(rng.uniform(1e-12, 1e-11), 15), 1e-7, 2.0), _p_ok)
    t.append(fn("Almost sure event, tiny target", "sims_needed", *a, hidden=True))
    for i in range(3):
        a = _draw(rng, lambda: (float(f"{10 ** rng.uniform(-7, -1):.3g}"), rng.choice([0.01, 0.05, 0.2]),
                                rng.choice([1.96, 2.0])), _rel_ok)
        t.append(fn(f"Relative target, hidden #{i + 1}", "sims_needed_relative", *a, hidden=True))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: worked example", "sims_needed_difference", 1.0, 1.0, 0.9, 0.03, 2.5, expected=[13889, 1389], **F),
        # perfectly correlated payoffs of equal size: the difference is known after one path
        fn("Follow-up: identical payoffs", "sims_needed_difference", 0.25, 0.25, 1.0, 2 ** -10, 2.0, expected=[524288, 1], **F),
        # rho = -1 doubles the per-path variance: 4 * 4 / 0.25 = 64 against 4 * 2 / 0.25 = 32
        fn("Follow-up: anti-correlated payoffs", "sims_needed_difference", 1.0, 1.0, -1.0, 0.5, 2.0, expected=[32, 64], **F),
        fn("Follow-up: different scales, strong correlation", "sims_needed_difference", 2.0, 0.5, 0.99, 0.003, 1.96, **F),
    ]
    for i in range(3):
        a = _draw(rng, lambda: (round(rng.uniform(0.1, 3), 3), round(rng.uniform(0.1, 3), 3),
                                round(rng.uniform(-0.5, 0.999), 3), round(rng.uniform(0.001, 0.05), 4), 1.96), _diff_ok)
        t.append(fn(f"Follow-up: hidden #{i + 1}", "sims_needed_difference", *a, hidden=True, **F))
    return t
