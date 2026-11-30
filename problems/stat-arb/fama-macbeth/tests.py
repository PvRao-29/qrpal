import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
FU = {"tag": "Follow-up"}

R0 = [[1, 3], [3, 5], [0, 2]]
X0 = [[[], []]] * 3
X1 = [[[0], [1], [2]]] * 3
R1 = [[1, 2, 3], [0, 3, 6], [2, 4, 6]]


def panel(rng, T_, N, K, premia, missing=0.05, persistence=0.0):
    """Characteristics are fresh z-scores each period; returns = intercept + premia_t . x + noise. With
    persistence > 0 the period premia follow an AR(1), so slopes are autocorrelated (Newey-West matters)."""
    R, X, shock = [], [], [0.0] * K
    for _ in range(T_):
        shock = [persistence * s + rng.gauss(0, 0.004) for s in shock]
        lam = [p + s for p, s in zip(premia, shock)]
        a = rng.gauss(0.0005, 0.01)
        r_t, x_t = [], []
        for _ in range(N):
            x = [round(rng.gauss(0, 1), 3) for _ in range(K)]
            r = round(a + sum(l * v for l, v in zip(lam, x)) + rng.gauss(0, 0.02), 5)
            if rng.random() < missing:
                r = None
            if rng.random() < missing:
                x = None
            r_t.append(r)
            x_t.append(x)
        R.append(r_t)
        X.append(x_t)
    return R, X


def tests():
    rng = random.Random(9515)
    p1 = panel(rng, 24, 30, 1, [0.002])
    p2 = panel(rng, 60, 80, 2, [0.003, -0.001], persistence=0.7)
    p3 = panel(rng, 120, 150, 3, [0.001, 0.0, 0.002], missing=0.1, persistence=0.4)
    # a period with identical exposures (singular) and one with too few stocks: both skipped
    bad_R, bad_X = [list(r) for r in p1[0]], [list(x) for x in p1[1]]
    bad_X[3] = [[0.5] for _ in bad_X[3]]
    bad_R[7] = [None] * (len(bad_R[7]) - 2) + bad_R[7][-2:]
    return [
        fn("Intercept only: averages of daily means", "fama_macbeth", R0, X0, expected=[[7 / 3], [math.sqrt(7)]], **T),
        fn("Exact lines each period", "fama_macbeth", R1, X1, expected=[[1.0, 2.0], [math.sqrt(3), 2 * math.sqrt(3)]], **T),
        fn("One usable period is not enough", "fama_macbeth", R1[:1], X1[:1], expected=None),
        fn("Too few stocks for the regressors", "fama_macbeth", [[1, 2], [3, 4]], [[[0], [1]], [[1], [2]]], expected=None),
        fn("A constant slope has no t-statistic", "fama_macbeth", [[1, 3, 5], [0, 2, 4]], X1[:2], expected=[[0.5, 2.0], [1.0, None]], **T),
        fn("Two years of monthly data, one characteristic", "fama_macbeth", *p1, **T),
        fn("Skips a singular period and a thin one", "fama_macbeth", bad_R, bad_X, **T),
        fn("Five years, two characteristics, hidden", "fama_macbeth", *p2, hidden=True, **T),
        fn("Ten years, three characteristics, hidden", "fama_macbeth", *p3, hidden=True, **T),

        fn("Follow-up: no lags", "fama_macbeth_nw", R1, X1, 0, expected=[3 / math.sqrt(2), 3 * math.sqrt(2)], **FU, **T),
        fn("Follow-up: one lag", "fama_macbeth_nw", R1, X1, 1, expected=[3.0, 6.0], **FU, **T),
        fn("Follow-up: one usable period", "fama_macbeth_nw", R1[:1], X1[:1], 2, expected=None, **FU),
        fn("Follow-up: monthly data, three lags", "fama_macbeth_nw", *p1, 3, **FU, **T),
        fn("Follow-up: persistent premia, six lags, hidden", "fama_macbeth_nw", *p2, 6, hidden=True, **FU, **T),
        fn("Follow-up: more lags than periods allow, hidden", "fama_macbeth_nw", R1, X1, 5, hidden=True, **FU, **T),
        fn("Follow-up: ten years, twelve lags, hidden", "fama_macbeth_nw", *p3, 12, hidden=True, **FU, **T),
    ]
