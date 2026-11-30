import math
import random
from engine.spec import fn

T = {"rtol": 1e-7, "atol": 1e-10}
FU = {"tag": "Follow-up"}

SMALL = [[0.010, 0.012, -0.004],
         [-0.006, -0.010, 0.002],
         [0.004, 0.006, 0.010],
         [0.000, -0.002, -0.006],
         [-0.008, -0.004, 0.004],
         [0.012, 0.010, -0.002]]
HAND = [[-2], [-2], [-2], [2], [2], [2]]


def panel(rng, T_, N, loadings_sd, n_factors, idio=0.01, reverting=0.0):
    """Returns from a factor model with n_factors market-like factors, plus idiosyncratic noise. With reverting > 0
    the idiosyncratic part is the change of an AR(1), so cumulative residuals mean-revert."""
    betas = [[rng.gauss(1.0 if j == 0 else 0.0, loadings_sd) for j in range(n_factors)] for _ in range(N)]
    level = [0.0] * N
    out = []
    for _ in range(T_):
        f = [rng.gauss(0, 0.012 / (j + 1)) for j in range(n_factors)]
        row = []
        for i in range(N):
            new = (1 - reverting) * level[i] + rng.gauss(0, idio)
            eps = new - level[i] if reverting else new
            level[i] = new
            row.append(round(sum(b * x for b, x in zip(betas[i], f)) + eps, 6))
        out.append(row)
    return out


def tests():
    rng = random.Random(9510)
    p1 = panel(rng, 60, 5, 0.3, 1)
    p2 = panel(rng, 120, 8, 0.5, 2, reverting=0.15)
    p3 = panel(rng, 250, 12, 0.6, 3, idio=0.008, reverting=0.1)
    p4 = panel(rng, 40, 6, 0.4, 2)
    mean = [sum(r[i] for r in SMALL) / 6 for i in range(3)]
    return [
        fn("No factors: residuals are demeaned returns", "pca_residuals", SMALL, 0,
           expected=[[r[i] - mean[i] for i in range(3)] for r in SMALL], **T),
        fn("As many factors as stocks: nothing is left", "pca_residuals", SMALL, 3, expected=[[0.0] * 3 for _ in SMALL], **T),
        fn("Worked example: one factor", "pca_residuals", SMALL, 1, **T),
        fn("Five stocks, one market factor", "pca_residuals", p1, 1, **T),
        fn("Six stocks, two factors", "pca_residuals", p4, 2, **T),
        fn("Eight stocks, two factors, hidden", "pca_residuals", p2, 2, hidden=True, **T),
        fn("Twelve stocks, three factors, hidden", "pca_residuals", p3, 3, hidden=True, **T),
        fn("Twelve stocks, one factor, hidden", "pca_residuals", p3, 1, hidden=True, **T),

        fn("Follow-up: s-score by hand", "s_scores", HAND, 0, expected=[(8 / 3) / math.sqrt(56 / 11)], **FU, **T),
        fn("Follow-up: no residual, no score", "s_scores", SMALL, 3, expected=[None, None, None], **FU),
        fn("Follow-up: worked example", "s_scores", SMALL, 1, **FU, **T),
        fn("Follow-up: five stocks", "s_scores", p1, 1, **FU, **T),
        fn("Follow-up: eight stocks, two factors, hidden", "s_scores", p2, 2, hidden=True, **FU, **T),
        fn("Follow-up: twelve stocks, three factors, hidden", "s_scores", p3, 3, hidden=True, **FU, **T),
    ]
