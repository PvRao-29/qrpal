import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}


def _sv(rng, k, lo, hi):
    return [round(rng.uniform(lo, hi), 3) for _ in range(k)]


def _design(rng, n, p):
    return [[round(rng.gauss(0, 1), 2) for _ in range(p)] for _ in range(n)]


def tests():
    rng = random.Random(1970)
    F = {"tag": "Follow-up"}
    t = [
        fn("No penalty: the rank", "ridge_df", [3, 2, 1], 0, expected=3.0, **T),
        fn("Equal singular values, lam = d^2", "ridge_df", [1, 1, 1, 1], 1, expected=2.0, **T),
        fn("Zero singular values spend nothing", "ridge_df", [2, 0, 0], 0, expected=1.0, **T),
        fn("Two directions, lam = 3", "ridge_df", [3, 1], 3, expected=1.0, **T),      # 9/12 + 1/4
        fn("Strong penalty: about sum d^2 / lam", "ridge_df", [3, 2, 1], 1e12, **T),
        fn("Five directions, lam = 0.37", "ridge_df", [0.5, 7, 0.01, 2.2, 1], 0.37, **T),
        fn("Inverse: half of four equal directions", "ridge_lambda_for_df", [1, 1, 1, 1], 2, expected=1.0, **T),
        fn("Inverse: one of two directions", "ridge_lambda_for_df", [3, 1], 1, expected=3.0, **T),
        fn("Inverse: one direction at half strength", "ridge_lambda_for_df", [2, 0, 0], 0.5, expected=4.0, **T),
        fn("Inverse: the full rank needs no penalty", "ridge_lambda_for_df", [3, 2, 0], 2, expected=0.0, **T),
        fn("Inverse: more than the rank is impossible", "ridge_lambda_for_df", [3, 2, 0], 2.5, expected=None),
        fn("Inverse: zero degrees of freedom needs lam = infinity", "ridge_lambda_for_df", [3, 2, 1], 0, expected=None),
        fn("Inverse: a tiny target", "ridge_lambda_for_df", [0.5, 7, 0.01, 2.2, 1], 1e-6, **T),
        fn("Inverse: just under the rank", "ridge_lambda_for_df", [0.5, 7, 0.01, 2.2, 1], 4.99, **T),
    ]
    t += [
        fn("Ten random directions", "ridge_df", _sv(rng, 10, 0.01, 20), 2.5, hidden=True, **T),
        fn("Tiny penalty", "ridge_df", _sv(rng, 6, 0.5, 5), 1e-9, hidden=True, **T),
        fn("Inverse: ten random directions, target 3.3", "ridge_lambda_for_df", _sv(rng, 10, 0.01, 20), 3.3, hidden=True, **T),
        fn("Inverse: singular values from 1e-3 to 1e3", "ridge_lambda_for_df", [1e3, 31.6, 1.0, 0.0316, 1e-3], 2.5, hidden=True, **T),
        fn("Inverse: repeated singular values", "ridge_lambda_for_df", [2, 2, 2, 0.5, 0.5], 1.25, hidden=True, **T),
        fn("Inverse: negative target", "ridge_lambda_for_df", [1, 2], -1, expected=None, hidden=True),
    ]
    t += [
        fn("Follow-up: two orthonormal columns", "ridge_lambda_for_df_design", [[1, 0], [0, 1], [0, 0]], 1, expected=1.0, **F, **T),
        # X'X = [[14, 14], [14, 14]]: one non-zero eigenvalue, 28
        fn("Follow-up: a duplicated column, half a degree of freedom", "ridge_lambda_for_df_design", [[1, 1], [2, 2], [3, 3]], 0.5,
           expected=28.0, **F, **T),
        fn("Follow-up: a duplicated column cannot give 1.5", "ridge_lambda_for_df_design", [[1, 1], [2, 2], [3, 3]], 1.5, expected=None, **F),
        fn("Follow-up: more columns than rows", "ridge_lambda_for_df_design", [[1, 0.5, -1, 2, 0], [0, 1, 1, -1, 3]], 1.2, **F, **T),
        fn("Follow-up: full rank with p > n needs no penalty", "ridge_lambda_for_df_design", [[1, 0.5, -1, 2, 0], [0, 1, 1, -1, 3]], 2,
           expected=0.0, **F, **T),
        fn("Follow-up: random 8 x 3 design", "ridge_lambda_for_df_design", _design(rng, 8, 3), 1.7, hidden=True, **F, **T),
        fn("Follow-up: random 3 x 8 design", "ridge_lambda_for_df_design", _design(rng, 3, 8), 2.2, hidden=True, **F, **T),
        fn("Follow-up: 6 x 6 with a column that is the sum of two others", "ridge_lambda_for_df_design",
           [r + [round(r[0] + r[1], 2)] for r in _design(rng, 6, 5)], 4.5, hidden=True, **F, **T),
        fn("Follow-up: the same, asking for six", "ridge_lambda_for_df_design",
           [r + [round(r[0] + r[1], 2)] for r in _design(rng, 6, 5)], 5.5, expected=None, hidden=True, **F),
    ]
    return t
