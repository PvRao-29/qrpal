import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(108)
    t = [
        fn("x^2, one trapezoid", "trapezoid", [1, 0, 0], 0.0, 1.0, 1, expected=0.5, **T),
        fn("x^2, two trapezoids", "trapezoid", [1, 0, 0], 0.0, 1.0, 2, expected=0.375, **T),
        # the error 1/24 at n = 2 falls to 1/96 at n = 4: four times smaller
        fn("x^2, four trapezoids", "trapezoid", [1, 0, 0], 0.0, 1.0, 4, expected=1 / 3 + 1 / 96, **T),
        fn("A line is exact with one trapezoid", "trapezoid", [2, 1], -1.0, 3.0, 1, expected=12.0, **T),
        fn("A constant", "trapezoid", [5], 2.0, 4.5, 3, expected=12.5, **T),
        fn("x^2 is exact for Simpson", "simpson", [1, 0, 0], 0.0, 1.0, 2, expected=1 / 3, **T),
        fn("A cubic is exact for Simpson", "simpson", [1, 0, 0, 0], 0.0, 1.0, 2, expected=0.25, **T),
        fn("A general cubic is exact too", "simpson", [2, -3, 0, 4], -1.0, 2.0, 4, expected=10.5, **T),
        # x^4: errors 1/120 at n = 2 and 1/1920 at n = 4: sixteen times smaller
        fn("x^4, two panels", "simpson", [1, 0, 0, 0, 0], 0.0, 1.0, 2, expected=5 / 24, **T),
        fn("x^4, four panels", "simpson", [1, 0, 0, 0, 0], 0.0, 1.0, 4, expected=77 / 384, **T),
        fn("Odd number of panels", "simpson", [1, 0, 0], 0.0, 1.0, 3, expected=None),
        fn("Zero panels", "simpson", [1, 0, 0], 0.0, 1.0, 0, expected=None),
    ]
    for i in range(3):
        coeffs = [rng.randint(-9, 9) for _ in range(rng.randint(3, 7))]
        a = round(rng.uniform(-2, 0.5), 2)
        t.append(fn(f"Random polynomial, trapezoid #{i + 1}", "trapezoid", coeffs, a, round(a + rng.uniform(0.5, 2.5), 2),
                    rng.randint(2, 40), hidden=True, **T))
    for i in range(3):
        coeffs = [rng.randint(-9, 9) for _ in range(rng.randint(5, 8))]
        a = round(rng.uniform(-2, 0.5), 2)
        t.append(fn(f"Random polynomial, Simpson #{i + 1}", "simpson", coeffs, a, round(a + rng.uniform(0.5, 2.5), 2),
                    2 * rng.randint(1, 20), hidden=True, **T))
    t.append(fn("Hidden odd panel count", "simpson", [1, 2, 3], 0.0, 2.0, 7, hidden=True))
    t.append(fn("Many panels", "simpson", [1, 0, -2, 0, 1, 0, 3], -2.0, 2.0, 2000, hidden=True, **T))

    t += [
        fn("Follow-up: two panels on [0, 1]", "normal_prob", 0.0, 1.0, 2, expected=0.3415290519962957, **T, **F),
        fn("Follow-up: one sigma, fine grid", "normal_prob", -1.0, 1.0, 1000, expected=0.6826894921370859, **T, **F),
        fn("Follow-up: two sigma, coarse grid", "normal_prob", -2.0, 2.0, 4, **T, **F),
        fn("Follow-up: odd panel count", "normal_prob", 0.0, 1.0, 5, expected=None, **F),
    ]
    for i in range(3):
        a = round(rng.uniform(-3, 1), 2)
        t.append(fn(f"Follow-up: random interval #{i + 1}", "normal_prob", a, round(a + rng.uniform(0.3, 3), 2),
                    2 * rng.randint(1, 8), hidden=True, **T, **F))
    t.append(fn("Follow-up: a tail interval", "normal_prob", 1.5, 4.0, 6, hidden=True, **T, **F))
    return t
