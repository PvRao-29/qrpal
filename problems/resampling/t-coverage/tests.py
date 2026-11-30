import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-15}


def tests():
    rng = random.Random(4604)
    th3 = math.atan(1.96 / math.sqrt(3))
    t = [
        # nu = 1 is the Cauchy: P(|T| <= z) = (2/pi) atan z
        fn("Two observations", "normal_interval_coverage", 2, 1.96, expected=2 / math.pi * math.atan(1.96), **T),
        # nu = 2: P(|T| <= z) = z / sqrt(2 + z^2)
        fn("Three observations", "normal_interval_coverage", 3, 1.96, expected=1.96 / math.sqrt(2 + 1.96 ** 2), **T),
        # nu = 3: (2/pi)(theta + sin theta cos theta), theta = atan(z / sqrt 3)
        fn("Four observations", "normal_interval_coverage", 4, 1.96,
           expected=2 / math.pi * (th3 + math.sin(th3) * math.cos(th3)), **T),
        fn("Ten observations", "normal_interval_coverage", 10, 1.96, **T),
        fn("One observation", "normal_interval_coverage", 1, 1.96, expected=None, **T),
        fn("A narrow band", "normal_interval_coverage", 7, 0.1, **T),
        fn("A million observations, z = 4", "normal_interval_coverage", 10 ** 6, 4.0, **T),
        fn("Critical value, ten observations", "t_critical", 10, 0.95, **T),
        fn("Critical value, two observations", "t_critical", 2, 0.95, expected=math.tan(0.95 * math.pi / 2), **T),
        # nu = 2: L = c / sqrt(2 + c^2)  =>  c = L sqrt(2 / (1 - L^2))
        fn("Critical value, three observations, 99%", "t_critical", 3, 0.99,
           expected=0.99 * math.sqrt(2 / (1 - 0.99 ** 2)), **T),
        fn("Critical value, one observation", "t_critical", 1, 0.95, expected=None, **T),
    ]
    for i in range(3):
        n = rng.choice([5, 12, 47, 380, 25000, 900000])
        t.append(fn(f"Coverage, hidden #{i + 1}", "normal_interval_coverage", n, round(rng.uniform(0.5, 3.5), 3),
                    hidden=True, **T))
    for i in range(3):
        n = rng.choice([4, 9, 33, 250, 100000])
        t.append(fn(f"Critical value, hidden #{i + 1}", "t_critical", n, rng.choice([0.5, 0.8, 0.9, 0.99, 0.999]),
                    hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        # t table: t_{0.95, 5} = 2.015 > 1.96 > t_{0.95, 6} = 1.943, so n = 7 is the first with 90% coverage
        fn("Follow-up: 90% from a 1.96 interval", "min_n_for_coverage", 1.96, 0.90, expected=7, **F),
        fn("Follow-up: 94%", "min_n_for_coverage", 1.96, 0.94, expected=30, **F),
        fn("Follow-up: beyond the limit", "min_n_for_coverage", 1.96, 0.951, expected=None, **F),
        fn("Follow-up: even two observations will do", "min_n_for_coverage", 1.0, 0.4, expected=2, **F),
        fn("Follow-up: 1.645 to 89%", "min_n_for_coverage", 1.645, 0.89, **F),
        # the limit is 0.95000421: a 1.96 interval needs tens of thousands of points to reach a full 95%
        fn("Follow-up: a full 95% from 1.96", "min_n_for_coverage", 1.96, 0.95, hidden=True, **F),
        fn("Follow-up: 2.576 to 98.5%", "min_n_for_coverage", 2.576, 0.985, hidden=True, **F),
        fn("Follow-up: one standard error to 68%", "min_n_for_coverage", 1.0, 0.68, hidden=True, **F),
    ]
    return t
