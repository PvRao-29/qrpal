import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(3509)
    L2, L3 = math.log(2), math.log(3)
    t = [
        fn("One draw tells you nothing", "expected_plugin_entropy", [0.5, 0.5], 1, expected=0.0, **T),
        # two draws: entropy ln 2 if they differ (probability 1/2), else 0
        fn("Fair coin, two draws", "expected_plugin_entropy", [0.5, 0.5], 2, expected=0.5 * L2, **T),
        # (3,0) or (0,3) w.p. 1/4: 0; (2,1) or (1,2) w.p. 3/4: ln 3 - (2/3) ln 2
        fn("Fair coin, three draws", "expected_plugin_entropy", [0.5, 0.5], 3, expected=0.75 * L3 - 0.5 * L2, **T),
        fn("Fair die, two draws", "expected_plugin_entropy", [1] * 6, 2, expected=L2 * 5 / 6, **T),
        fn("Twenty symbols, ten draws", "expected_plugin_entropy", [1] * 20, 10, **T),
        fn("A certain outcome", "expected_plugin_entropy", [1.0, 0.0], 10, expected=0.0, **T),
        fn("Skewed source, 30 draws", "expected_plugin_entropy", [0.6, 0.3, 0.1], 30, **T),
        fn("Miller-Madow, balanced counts", "miller_madow", [5, 5], expected=L2 + 1 / 20, **T),
        fn("Miller-Madow, one symbol seen", "miller_madow", [0, 7, 0], expected=0.0, **T),
        fn("Miller-Madow, with a zero count", "miller_madow", [1, 2, 0, 1], **T),
        fn("Plug-in MI, one pair", "expected_plugin_mi", [[1, 2], [3, 1]], 1, expected=0.0, **T),
        fn("Plug-in MI of independent coins, 12 pairs", "expected_plugin_mi", [[1, 1], [1, 1]], 12, **T),
        fn("Plug-in MI of dependent coins, 12 pairs", "expected_plugin_mi", [[3, 1], [1, 3]], 12, **T),
    ]
    p30 = [rng.random() for _ in range(30)]
    t += [
        fn("Many symbols, few draws", "expected_plugin_entropy", p30, 15, hidden=True, **T),
        fn("Fifty symbols, 10000 draws", "expected_plugin_entropy", [1] * 50, 10000, hidden=True, **T),
        fn("A rare symbol, 1000 draws", "expected_plugin_entropy", [0.999999, 1e-6], 1000, hidden=True, **T),
        fn("Random source, 7 draws", "expected_plugin_entropy", [rng.random() for _ in range(5)], 7, hidden=True,
           **T),
        fn("Miller-Madow, random counts", "miller_madow", [rng.randint(0, 40) for _ in range(12)], hidden=True, **T),
        fn("Plug-in MI, independent 4 x 4, 50 pairs", "expected_plugin_mi", [[1] * 4] * 4, 50, hidden=True, **T),
        fn("Plug-in MI, random 3 x 4, 500 pairs", "expected_plugin_mi",
           [[rng.randint(1, 9) for _ in range(4)] for _ in range(3)], 500, hidden=True, **T),
        fn("Plug-in MI, random 2 x 3, 9 pairs", "expected_plugin_mi",
           [[rng.randint(0, 9) for _ in range(3)] for _ in range(2)], 9, hidden=True, **T),
    ]
    t += [
        fn("Follow-up: Miller-Madow on average, two draws of a coin", "expected_mm_entropy", [0.5, 0.5], 2,
           # 1/2 ln 2 + E[K_hat - 1] / 4 = 1/2 ln 2 + (1/2) / 4
           expected=0.5 * L2 + 0.125, **F, **T),
        fn("Follow-up: Miller-Madow on average, twenty symbols, ten draws", "expected_mm_entropy", [1] * 20, 10, **F,
           **T),
        fn("Follow-up: Miller-Madow on average, four symbols, 1000 draws", "expected_mm_entropy", [1] * 4, 1000, **F,
           **T),
        # plug-in ln 2; Kx = Ky = Kxy = 2: correction (1 + 1 - 1) / 40
        fn("Follow-up: corrected MI, perfect dependence", "mm_mutual_information", [[10, 0], [0, 10]],
           expected=L2 + 1 / 40, **F, **T),
        # plug-in 0; Kxy = 4: correction (1 + 1 - 3) / 40, negative
        fn("Follow-up: corrected MI, independent table", "mm_mutual_information", [[5, 5], [5, 5]],
           expected=-1 / 40, **F, **T),
        fn("Follow-up: corrected MI, a 2 x 3 table", "mm_mutual_information", [[8, 3, 0], [2, 6, 5]], **F, **T),
        fn("Follow-up: Miller-Madow on average, undersampled", "expected_mm_entropy", p30, 15, hidden=True, **F, **T),
        fn("Follow-up: Miller-Madow on average, 5000 draws", "expected_mm_entropy",
           [rng.random() for _ in range(10)], 5000, hidden=True, **F, **T),
        fn("Follow-up: corrected MI, random 4 x 5 table", "mm_mutual_information",
           [[rng.randint(0, 30) for _ in range(5)] for _ in range(4)], hidden=True, **F, **T),
    ]
    return t
