import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
C3 = [[0.04, 0.012, 0.006], [0.012, 0.0225, 0.009], [0.006, 0.009, 0.0625]]
W3 = [0.5, 0.3, 0.2]


def _cov(rng, n):
    vol = [rng.uniform(0.1, 0.35) for _ in range(n)]
    load = [rng.uniform(0.3, 0.9) for _ in range(n)]
    c = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            rho = 1.0 if i == j else 0.8 * load[i] * load[j]
            c[i][j] = c[j][i] = round(vol[i] * vol[j] * rho, 6)
    return c


def _weights(rng, n):
    w = [rng.uniform(0.2, 1.0) for _ in range(n)]
    return [round(v / sum(w), 4) for v in w]


def _omega_he_litterman(cov, tau, P):
    """Omega = diag(P tau S P'), each view as uncertain as the prior on its portfolio."""
    n, k = len(cov), len(P)
    d = [tau * sum(P[u][i] * cov[i][j] * P[u][j] for i in range(n) for j in range(n)) for u in range(k)]
    return [[round(d[u], 8) if u == v else 0.0 for v in range(k)] for u in range(k)]


def tests():
    rng = random.Random(9707)
    V = [[1, -1, 0]]
    t = [
        fn("Implied returns, one asset", "implied_returns", [[0.04]], [1.0], 2.5, expected=[0.1], **T),
        fn("Implied returns, three assets", "implied_returns", C3, W3, 3, expected=[0.0744, 0.04365, 0.0546], **T),
        # equal precision: halfway between 0.10 and 0.15
        fn("One asset, view as certain as the prior", "bl_posterior", [[0.04]], [1.0], 2.5, 0.05, [[1]], [0.15], [[0.002]],
           expected=[0.125], **T),
        fn("No views: the prior", "bl_posterior", C3, W3, 3, 0.05, [], [], [], expected=[0.0744, 0.04365, 0.0546], **T),
        fn("A view that agrees with the prior", "bl_posterior", C3, W3, 3, 0.05, V, [0.0744 - 0.04365], [[0.0005]],
           expected=[0.0744, 0.04365, 0.0546], **T),
        fn("Relative view", "bl_posterior", C3, W3, 3, 0.05, V, [0.02], [[0.0005]], **T),
        fn("Certain views (Omega = 0)", "bl_posterior", C3, W3, 3, 0.05, [[1, -1, 0], [0, 0, 1]], [0.02, 0.08], [[0, 0], [0, 0]], **T),
        fn("Two certain views that say the same thing", "bl_posterior", C3, W3, 3, 0.05, [[1, -1, 0], [2, -2, 0]], [0.02, 0.04],
           [[0, 0], [0, 0]], expected=None),
        fn("Absolute and relative views", "bl_posterior", C3, W3, 3, 0.025, [[0, 0, 1], [1, -1, 0]], [0.07, 0.01],
           [[0.0004, 0.0], [0.0, 0.0002]], **T),
    ]
    C6 = _cov(rng, 6)
    W6 = _weights(rng, 6)
    P6 = [[1, 0, -1, 0, 0, 0], [0, 0.5, 0, 0.5, -1, 0], [0, 0, 0, 0, 0, 1]]
    C8 = _cov(rng, 8)
    W8 = _weights(rng, 8)
    P8 = [[round(rng.uniform(-1, 1), 2) for _ in range(8)] for _ in range(4)]
    t += [
        fn("Six assets, three views, He-Litterman Omega", "bl_posterior", C6, W6, 2.5, 0.05, P6, [0.01, -0.02, 0.09],
           _omega_he_litterman(C6, 0.05, P6), hidden=True, **T),
        fn("Eight assets, four random views", "bl_posterior", C8, W8, 3.0, 0.1, P8, [round(rng.uniform(-0.05, 0.1), 3) for _ in range(4)],
           [[0.001 if u == v else 0.0002 for v in range(4)] for u in range(4)], hidden=True, **T),
        fn("Very uncertain view: almost the prior", "bl_posterior", C3, W3, 3, 0.05, V, [0.2], [[1e6]], hidden=True, **T),
        fn("Tiny tau: almost no update", "bl_posterior", C6, W6, 2.5, 1e-6, P6, [0.01, -0.02, 0.09],
           [[0.001, 0, 0], [0, 0.001, 0], [0, 0, 0.001]], hidden=True, **T),
    ]
    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: posterior covariance, one asset", "bl_posterior_cov", [[0.04]], 0.05, [[1]], [[0.002]], expected=[[0.001]], **F, **T),
        fn("Follow-up: posterior covariance, no views", "bl_posterior_cov", C3, 0.05, [], [],
           expected=[[0.05 * v for v in row] for row in C3], **F, **T),
        fn("Follow-up: posterior covariance, relative view", "bl_posterior_cov", C3, 0.05, V, [[0.0005]], **F, **T),
        fn("Follow-up: posterior covariance, certain views", "bl_posterior_cov", C3, 0.05, [[1, -1, 0], [0, 0, 1]], [[0, 0], [0, 0]], **F, **T),
        fn("Follow-up: tilt for one relative view", "view_tilts", C3, W3, 3, 0.05, V, [0.02], [[0.0005]], **F, **T),
        fn("Follow-up: no views, no tilts", "view_tilts", C3, W3, 3, 0.05, [], [], [], expected=[], **F),
        fn("Follow-up: tilts, redundant certain views", "view_tilts", C3, W3, 3, 0.05, [[1, -1, 0], [2, -2, 0]], [0.02, 0.04],
           [[0, 0], [0, 0]], expected=None, **F),
        fn("Follow-up: tilts, six assets", "view_tilts", C6, W6, 2.5, 0.05, P6, [0.01, -0.02, 0.09],
           _omega_he_litterman(C6, 0.05, P6), hidden=True, **F, **T),
        fn("Follow-up: posterior covariance, eight assets", "bl_posterior_cov", C8, 0.1, P8,
           [[0.001 if u == v else 0.0002 for v in range(4)] for u in range(4)], hidden=True, **F, **T),
    ]
    return t
