import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
R = {"rtol": 1e-9, "atol": 0.0}          # relative only: the answers are far below 1e-12
F = {"tag": "Follow-up"}


def _pd(rng, d):
    a = [[round(rng.gauss(0, 1), 3) for _ in range(d)] for _ in range(d)]
    return [[round(sum(a[i][m] * a[j][m] for m in range(d)) + (0.3 if i == j else 0.0), 6) for j in range(d)]
            for i in range(d)]


def tests():
    rng = random.Random(3503)
    t = [
        fn("Independent", "mi_bits", 0.0, expected=0.0, **T),
        # 1 - 0.36 = 0.64 = (4/5)^2, so I = log2(5/4)
        fn("Correlation 0.6", "mi_bits", 0.6, expected=math.log2(1.25), **T),
        fn("Correlation -0.6", "mi_bits", -0.6, expected=math.log2(1.25), **T),
        # 1 - 3/4 = 1/4: exactly one bit
        fn("Correlation sqrt(3)/2", "mi_bits", math.sqrt(3) / 2, expected=1.0, **T),
        fn("A forecast with IC 0.05", "mi_bits", 0.05, **T),
        fn("Perfect correlation", "mi_bits", 1.0, expected=None),
        fn("Perfect negative correlation", "mi_bits", -1.0, expected=None),
        fn("Signal as strong as the noise", "noisy_signal_mi_bits", 1.0, 1.0, expected=0.5, **T),
        fn("Signal-to-noise ratio 3", "noisy_signal_mi_bits", 3.0, 1.0, expected=1.0, **T),
        fn("No signal", "noisy_signal_mi_bits", 0.0, 2.0, expected=0.0, **T),
        fn("No noise", "noisy_signal_mi_bits", 1.0, 0.0, expected=None),
        fn("Weak signal, variance 0.01 against 4", "noisy_signal_mi_bits", 0.01, 4.0, **T),
    ]
    t += [
        fn("Correlation 1e-8", "mi_bits", 1e-8, hidden=True, **R),
        fn("Correlation 1 - 1e-12", "mi_bits", 1 - 1e-12, hidden=True, **T),
        fn("Correlation -0.999", "mi_bits", -0.999, hidden=True, **T),
        fn("Random correlation", "mi_bits", round(rng.uniform(-1, 1), 6), hidden=True, **T),
        fn("Signal-to-noise 1e-12", "noisy_signal_mi_bits", 1e-12, 1.0, hidden=True, **R),
        fn("Signal-to-noise 1e12", "noisy_signal_mi_bits", 1e6, 1e-6, hidden=True, **T),
        fn("Random signal and noise", "noisy_signal_mi_bits", round(math.exp(rng.uniform(-4, 4)), 6),
           round(math.exp(rng.uniform(-4, 4)), 6), hidden=True, **T),
    ]
    t += [
        fn("Follow-up: two coordinates, correlation 0.6", "gaussian_mi_bits", [[1.0, 0.6], [0.6, 1.0]], 1,
           expected=math.log2(1.25), **F, **T),
        # X ~ N(0, 1) seen twice through independent unit noise: Var(X | Y1, Y2) = 1/3
        fn("Follow-up: two noisy looks at one signal", "gaussian_mi_bits",
           [[1.0, 1.0, 1.0], [1.0, 2.0, 1.0], [1.0, 1.0, 2.0]], 1, expected=0.5 * math.log2(3), **F, **T),
        fn("Follow-up: independent blocks", "gaussian_mi_bits",
           [[2.0, 0.5, 0.0, 0.0], [0.5, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, -0.3], [0.0, 0.0, -0.3, 3.0]], 2,
           expected=0.0, **F, **T),
        fn("Follow-up: X is a pair", "gaussian_mi_bits",
           [[1.0, 0.2, 0.5], [0.2, 1.0, 0.4], [0.5, 0.4, 1.0]], 2, **F, **T),
        fn("Follow-up: random 4 x 4, split 2 + 2", "gaussian_mi_bits", _pd(rng, 4), 2, hidden=True, **F, **T),
        fn("Follow-up: random 3 x 3, split 1 + 2", "gaussian_mi_bits", _pd(rng, 3), 1, hidden=True, **F, **T),
        fn("Follow-up: random 4 x 4, split 3 + 1", "gaussian_mi_bits", _pd(rng, 4), 3, hidden=True, **F, **T),
    ]
    return t
