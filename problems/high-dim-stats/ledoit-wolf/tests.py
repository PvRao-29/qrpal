import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}

# Worked by hand (see notes.md): S = diag(2, 0.5), m = 1.25, d2 = 0.5625, bb2 = 0.53125, delta = 17/18
AXES = [[2, 0], [0, 1], [-2, 0], [0, -1]]
# S = diag(6, 0), m = 3, d2 = 9, bb2 = 27/9 = 3, delta = 1/3, Sigma_hat = diag(5, 1)
ONE_AXIS = [[3, 0], [0, 0], [-3, 0]]
# three observations of three variables, each row a unit vector: bb2 = d2 = 2/81, delta = 1, Sigma_hat = (2/9) I
EYE3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
CLIPPED = [[2, -1, 2, -3], [3, -2, -3, -3], [-3, 2, -1, 0], [3, 0, -2, -2], [3, 3, 3, 2], [2, 0, 0, 3]]


def _returns(rng, T, N, factor=0.0, scale=0.01):
    """T days of N returns: a common factor with loading `factor` plus independent noise, rounded to 1e-6."""
    out = []
    for _ in range(T):
        f = rng.gauss(0, 1)
        out.append([round(scale * (factor * f + rng.gauss(0, 1 + 0.2 * j)), 6) for j in range(N)])
    return out


def tests():
    rng = random.Random(2003)
    F = {"tag": "Follow-up"}
    t = [
        fn("Two axes by hand: the intensity", "lw_shrinkage", AXES, expected=17 / 18, **T),
        fn("Two axes by hand: the estimate", "lw_covariance", AXES, expected=[[93 / 72, 0.0], [0.0, 87 / 72]], **T),
        fn("One variable never moves: the intensity", "lw_shrinkage", ONE_AXIS, expected=1 / 3, **T),
        fn("One variable never moves: the estimate", "lw_covariance", ONE_AXIS, expected=[[5.0, 0.0], [0.0, 1.0]], **T),
        fn("Already a multiple of the identity", "lw_shrinkage", [[1, 0], [-1, 0], [0, 1], [0, -1]], expected=0.0, **T),
        fn("Two observations: every outer product equals S", "lw_covariance", [[1, 2], [3, 5]],
           expected=[[1.0, 1.5], [1.5, 2.25]], **T),
        fn("Full shrinkage", "lw_covariance", EYE3, expected=[[2 / 9, 0, 0], [0, 2 / 9, 0], [0, 0, 2 / 9]], **T),
        fn("Noise exceeds dispersion: the intensity is clipped at 1", "lw_shrinkage", CLIPPED, expected=1.0, **T),
        fn("One variable", "lw_covariance", [[0.01], [-0.02], [0.03], [0.0]], expected=[[0.000325]], **T),
        fn("Ten days of five returns", "lw_covariance", _returns(rng, 10, 5, factor=0.8), **T),
    ]
    t += [
        fn("Fewer days than assets: 6 days, 10 assets", "lw_shrinkage", _returns(rng, 6, 10, factor=0.5), hidden=True, **T),
        fn("Fewer days than assets: the estimate", "lw_covariance", _returns(rng, 6, 10, factor=0.5), hidden=True, **T),
        fn("A strong factor: little shrinkage", "lw_shrinkage", _returns(rng, 40, 6, factor=4.0), hidden=True, **T),
        fn("Long sample: intensity near zero", "lw_shrinkage", _returns(rng, 200, 4, factor=1.0), hidden=True, **T),
        fn("Pure noise, 20 days, 8 assets", "lw_covariance", _returns(rng, 20, 8), hidden=True, **T),
        fn("Large offsets in the levels", "lw_covariance", [[v + 1000.0 for v in r] for r in _returns(rng, 12, 4, 1.0, 1.0)],
           hidden=True, **T),
    ]
    t += [
        fn("Follow-up: condition number, two axes", "lw_condition_number", AXES, expected=31 / 29, **F, **T),
        fn("Follow-up: condition number, one variable never moves", "lw_condition_number", ONE_AXIS, expected=5.0, **F, **T),
        fn("Follow-up: two observations stay singular", "lw_condition_number", [[1, 2], [3, 5]], expected=None, **F),
        fn("Follow-up: full shrinkage is perfectly conditioned", "lw_condition_number", EYE3, expected=1.0, **F, **T),
        fn("Follow-up: 6 days, 10 assets", "lw_condition_number", _returns(rng, 6, 10, factor=0.5), hidden=True, **F, **T),
        fn("Follow-up: 30 days, 8 assets", "lw_condition_number", _returns(rng, 30, 8, factor=1.5), hidden=True, **F, **T),
    ]
    return t
