import math
import random
from engine.spec import fn

T = {"rtol": 1e-8, "atol": 1e-11}
MU, C = [0.08, 0.10], [[0.04, 0], [0, 0.09]]
OM = [[0.01, 0], [0, 0.04]]
# Omega = Sigma, budgeted: w = w_gmv + t z with w_gmv = (9/13, 4/13), z = (-2/13, 2/13), and t solving
# t = 1 / (g + k / s), s^2 = 1/a + t^2 (d/a), a = 325/9, d/a = 1/325. Pick t = 1/4 and g = 2: k = 2 s.
K_PIN = 2 * math.sqrt(9.0625 / 325)
THETA = math.sqrt(0.16 + 1 / 9)


def _pd(rng, n, scale):
    A = [[rng.gauss(0, 1) for _ in range(n)] for _ in range(n + 3)]
    return [[round(scale * (sum(A[k][i] * A[k][j] for k in range(n + 3)) / (n + 3) + (0.3 if i == j else 0.0)), 8)
             for j in range(n)] for i in range(n)]


def tests():
    rng = random.Random(9715)
    t = [
        # 0.09 - 0.5 sqrt(0.25 * 0.01 + 0.25 * 0.04)
        fn("Worst case: worked example", "worst_case_mean", [0.5, 0.5], MU, OM, 0.5, expected=0.09 - 0.5 * math.sqrt(0.0125), **T),
        fn("Worst case: no uncertainty", "worst_case_mean", [0.3, 0.7], MU, OM, 0.0, expected=0.094, **T),
        fn("Worst case: a short position", "worst_case_mean", [1.5, -0.5], MU, OM, 1.0, **T),
        fn("No uncertainty: plain mean-variance", "robust_weights", MU, C, C, 2, 0.0, expected=[8 / 13, 5 / 13], **T),
        fn("Omega = Sigma, constructed root", "robust_weights", MU, C, C, 2, K_PIN, expected=[8.5 / 13, 4.5 / 13], **T),
        fn("General Omega", "robust_weights", MU, C, OM, 3, 0.5, **T),
        fn("Huge uncertainty: towards the minimum-Omega portfolio", "robust_weights", MU, C, OM, 3, 1e4, **T),
        fn("One asset", "robust_weights", [0.05], [[0.04]], [[0.01]], 2, 1.0, expected=[1.0], **T),
        fn("Three assets, correlated", "robust_weights", [0.06, 0.05, 0.07], [[0.04, 0.012, 0.0], [0.012, 0.0225, 0.009], [0.0, 0.009, 0.0625]],
           [[0.004, 0.0012, 0.0], [0.0012, 0.00225, 0.0009], [0.0, 0.0009, 0.00625]], 4, 1.5, **T),
    ]
    n6, n8 = 6, 8
    t += [
        fn("Six assets", "robust_weights", [round(rng.uniform(0.0, 0.12), 4) for _ in range(n6)], _pd(rng, n6, 0.05),
           _pd(rng, n6, 0.002), 3.0, 2.0, hidden=True, **T),
        fn("Eight assets, small kappa", "robust_weights", [round(rng.uniform(-0.02, 0.12), 4) for _ in range(n8)], _pd(rng, n8, 0.04),
           _pd(rng, n8, 0.001), 5.0, 0.1, hidden=True, **T),
        fn("Eight assets, large kappa", "robust_weights", [round(rng.uniform(-0.02, 0.12), 4) for _ in range(n8)], _pd(rng, n8, 0.04),
           _pd(rng, n8, 0.001), 1.0, 25.0, hidden=True, **T),
        fn("Worst case: six assets", "worst_case_mean", [round(rng.uniform(-0.5, 1), 3) for _ in range(n6)],
           [round(rng.uniform(0.0, 0.12), 4) for _ in range(n6)], _pd(rng, n6, 0.002), 1.7, hidden=True, **T),
    ]
    F = {"tag": "Follow-up"}
    t += [
        # Omega = Sigma: w = (1/g)(1 - k/theta) S^-1 m, S^-1 m = (2, 10/9)
        fn("Follow-up: Omega = Sigma, shrink the position", "robust_weights_unbudgeted", MU, C, C, 2, 0.2,
           expected=[(1 - 0.2 / THETA) / 2 * 2, (1 - 0.2 / THETA) / 2 * 10 / 9], **F, **T),
        fn("Follow-up: inside the ellipsoid of zero: stay in cash", "robust_weights_unbudgeted", MU, C, C, 2, 0.6, expected=[0.0, 0.0], **F, **T),
        fn("Follow-up: no uncertainty", "robust_weights_unbudgeted", MU, C, OM, 2, 0.0, expected=[1.0, 5 / 9], **F, **T),
        fn("Follow-up: general Omega", "robust_weights_unbudgeted", MU, C, OM, 3, 0.5, **F, **T),
        # m' Omega^-1 m = 0.64 + 0.25 = 0.89: kappa = 0.95 is enough to stay out
        fn("Follow-up: general Omega, too uncertain", "robust_weights_unbudgeted", MU, C, OM, 3, 0.95, expected=[0.0, 0.0], **F, **T),
        fn("Follow-up: six assets", "robust_weights_unbudgeted", [round(rng.uniform(0.0, 0.12), 4) for _ in range(n6)], _pd(rng, n6, 0.05),
           _pd(rng, n6, 0.002), 3.0, 1.0, hidden=True, **F, **T),
    ]
    return t
