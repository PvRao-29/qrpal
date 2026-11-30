import random
from engine.spec import fn

T = {"rtol": 1e-9}                                        # closed forms
FU = {"tag": "Follow-up", "rtol": 1e-6, "atol": 1e-9}     # iterative; atol lets an exact 0.0 match

ROT = [[0.6, -0.8], [0.8, 0.6]]                           # orthonormal columns
PAIR = [[1, 0], [1, 1], [0, 1]]                           # with y = [4, 5, 7]: X'y = [9, 12], OLS = [2, 5]


def _vec(rng, n, lo, hi):
    return [round(rng.uniform(lo, hi), 2) for _ in range(n)]


def _design(rng, n, p):
    """Correlated columns (a shared factor plus noise), so coordinate descent needs many sweeps to settle."""
    out = []
    for _ in range(n):
        f = rng.uniform(-2, 2)
        out.append([round(0.8 * f + rng.uniform(-1, 1), 2) for _ in range(p)])
    return out


def _xty_max(X, y):
    return max(abs(sum(row[j] * yi for row, yi in zip(X, y))) for j in range(len(X[0])))


def tests():
    rng = random.Random(29)
    t = [
        fn("Soft threshold: above the band", "soft_threshold", 3, 1, expected=2.0, **T),
        fn("Soft threshold: below the band", "soft_threshold", -3, 1, expected=-2.0, **T),
        fn("Soft threshold: inside the band", "soft_threshold", 0.5, 1, expected=0.0, **T),
        fn("One predictor", "lasso_1d", [1, 2, 3], [2, 4, 6], 7, expected=1.5, **T),
        fn("One predictor, heavily penalised", "lasso_1d", [1, 2, 3], [2, 4, 6], 28, expected=0.0, **T),
        fn("One predictor, all-zero x", "lasso_1d", [0, 0, 0], [1, 2, 3], 1, expected=0.0, **T),
        fn("CD: orthonormal columns need one sweep", "lasso_cd", ROT, [1, 2], 1, 1, expected=[1.2, 0.0], **FU),
        fn("CD: one sweep", "lasso_cd", PAIR, [4, 5, 7], 3, 1, expected=[3.0, 3.0], **FU),
        fn("CD: two sweeps", "lasso_cd", PAIR, [4, 5, 7], 3, 2, expected=[1.5, 3.75], **FU),
        fn("CD: run to the fixed point", "lasso_cd", PAIR, [4, 5, 7], 3, 100, expected=[1.0, 4.0], **FU),
        fn("CD: a larger penalty drops a predictor", "lasso_cd", PAIR, [4, 5, 7], 8, 100, expected=[0.0, 2.0], **FU),
        fn("CD: a penalty large enough to zero everything", "lasso_cd", PAIR, [4, 5, 7], 12, 5, expected=[0.0, 0.0], **FU),
        fn("CD: an all-zero column stays at zero", "lasso_cd", [[1, 0], [2, 0], [3, 0]], [2, 4, 6], 7, 3, expected=[1.5, 0.0], **FU),
    ]
    for i in range(2):
        x, y = _vec(rng, 8, -2, 2), _vec(rng, 8, -5, 5)
        cap = abs(sum(a * b for a, b in zip(x, y)))
        t.append(fn(f"Random single predictor #{i + 1}", "lasso_1d", x, y, round(rng.uniform(0.2, 0.7) * cap, 3), hidden=True, **T))
    for sweeps in [1, 2, 4, 9]:
        n, p = rng.randint(6, 12), rng.randint(3, 5)
        X, y = _design(rng, n, p), _vec(rng, n, -5, 5)
        lam = round(rng.uniform(0.05, 0.3) * _xty_max(X, y), 3)
        t.append(fn(f"CD: random design, {sweeps} sweep{'s' if sweeps > 1 else ''}", "lasso_cd", X, y, lam, sweeps, hidden=True, **FU))
    X, y = _design(rng, 12, 4), _vec(rng, 12, -5, 5)
    t.append(fn("CD: random design at the fixed point", "lasso_cd", X, y, round(0.2 * _xty_max(X, y), 3), 500, hidden=True, **FU))
    return t
