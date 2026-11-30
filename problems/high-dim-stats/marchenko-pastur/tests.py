import math
import random
from engine.spec import fn

E = {"rtol": 1e-9, "atol": 1e-12}       # the edges are a closed form
T = {"rtol": 1e-8, "atol": 1e-10}       # the fraction: closed form, or a careful numerical integral

# y = 1, sigma2 = 1: the density sqrt(x (4 - x)) / (2 pi x) on [0, 4]. With x = 2 - 2 cos u the mass below
# x is (u + sin u) / pi, worked out by hand; so the mass above 1 (u = pi/3) and above 2 (u = pi/2) are:
ABOVE_1 = 2 / 3 - math.sqrt(3) / (2 * math.pi)
ABOVE_2 = 1 / 2 - 1 / math.pi


def tests():
    rng = random.Random(4417)
    F = {"tag": "Follow-up"}
    t = [
        fn("Four times as many days as assets", "mp_edges", 0.25, 1.0, expected=[0.25, 2.25], **E),
        fn("As many days as assets: the lower edge touches zero", "mp_edges", 1.0, 1.0, expected=[0.0, 4.0], **E),
        fn("Four times as many assets as days", "mp_edges", 4.0, 1.0, expected=[1.0, 9.0], **E),
        fn("Daily variance 0.0004, y = 0.5", "mp_edges", 0.5, 0.0004, **E),
        fn("Square case, mass above 1", "mp_fraction_above", 1.0, 1.0, 1.0, expected=ABOVE_1, **T),
        fn("Square case, mass above 2", "mp_fraction_above", 1.0, 1.0, 2.0, expected=ABOVE_2, **T),
        fn("Threshold below the lower edge", "mp_fraction_above", 0.25, 1.0, 0.1, expected=1.0, **T),
        fn("Threshold above the upper edge", "mp_fraction_above", 0.25, 1.0, 3.0, expected=0.0, **T),
        fn("More assets than days: the atom at zero is not above 0.5", "mp_fraction_above", 4.0, 1.0, 0.5, expected=0.25, **T),
        fn("100 assets, 500 days, above 1.5", "mp_fraction_above", 0.2, 1.0, 1.5, **T),
        fn("Scale: sigma2 = 2 doubles every eigenvalue", "mp_fraction_above", 1.0, 2.0, 4.0, expected=ABOVE_2, **T),
    ]
    # hidden: the regimes where closed forms lose digits or the support degenerates
    t += [
        fn("Very long sample, y = 1e-4", "mp_edges", 1e-4, 1.0, expected=[0.9801, 1.0201], hidden=True, **E),
        fn("y = 0.999", "mp_edges", 0.999, 1.0, hidden=True, **E),
        fn("y = 37.5, sigma2 = 2.5", "mp_edges", 37.5, 2.5, hidden=True, **E),
        fn("y = 0.999, threshold near the lower edge", "mp_fraction_above", 0.999, 1.0, 0.001, hidden=True, **T),
        fn("y = 1.001, sigma2 = 2", "mp_fraction_above", 1.001, 2.0, 4.0, hidden=True, **T),
        fn("Very long sample, y = 1e-4, threshold at the middle", "mp_fraction_above", 1e-4, 1.0, 1.0001, hidden=True, **T),
        fn("y = 20, just below the upper edge", "mp_fraction_above", 20.0, 1.0, (1 + math.sqrt(20)) ** 2 - 0.01, hidden=True, **T),
        fn("y = 0.5, just above the lower edge", "mp_fraction_above", 0.5, 1.0, (1 - math.sqrt(0.5)) ** 2 + 1e-6, hidden=True, **T),
    ]
    for _ in range(3):
        y = round(rng.uniform(0.05, 3.0), 3)
        s2 = round(rng.uniform(0.2, 3.0), 2)
        a, b = s2 * (1 - math.sqrt(y)) ** 2, s2 * (1 + math.sqrt(y)) ** 2
        t.append(fn(f"Random y = {y}, sigma2 = {s2}", "mp_fraction_above", y, s2, round(rng.uniform(a, b), 4), hidden=True, **T))
    t += [
        fn("Follow-up: square case, the level with 1/2 - 1/pi above it", "mp_quantile_above", 1.0, 1.0, ABOVE_2, expected=2.0, **F, **T),
        fn("Follow-up: square case, the level with mass above 1", "mp_quantile_above", 1.0, 1.0, ABOVE_1, expected=1.0, **F, **T),
        fn("Follow-up: 100 assets, 500 days, top 1%", "mp_quantile_above", 0.2, 1.0, 0.01, **F, **T),
        fn("Follow-up: the whole continuous part is not a quantile", "mp_quantile_above", 4.0, 1.0, 0.25, expected=None, **F),
        fn("Follow-up: zero fraction", "mp_quantile_above", 0.5, 1.0, 0.0, expected=None, **F),
        fn("Follow-up: y = 3, sigma2 = 0.5, top 5%", "mp_quantile_above", 3.0, 0.5, 0.05, hidden=True, **F, **T),
        fn("Follow-up: y = 0.999, half the mass", "mp_quantile_above", 0.999, 1.0, 0.5, hidden=True, **F, **T),
        fn("Follow-up: y = 1e-3, top 0.1%", "mp_quantile_above", 1e-3, 1.0, 0.001, hidden=True, **F, **T),
    ]
    return t
