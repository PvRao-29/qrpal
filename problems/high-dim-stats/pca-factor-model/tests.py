import math
import random
from engine.spec import fn

T = {"rtol": 1e-8, "atol": 1e-10}


# ---- block-equicorrelation matrices scaled by s2, k = number of blocks: closed forms with no eigen-solver.
# A block of size m with correlation rho has top eigenvalue 1 + (m - 1) rho on its ones vector, and 1 - rho
# elsewhere. Keeping every block's top eigenvalue gives B = (lam / m) J on the block and D = 1 - lam / m, so the
# block of F is d I + a J with a = lam / m, d = 1 - a. Sherman-Morrison: (d I + a J)^-1 = (I - a / (d + m a) J) / d,
# and det(d I + a J) = d^(m - 1) (d + m a).

def _blocks(spec, s2=1.0):
    n = sum(m for m, _ in spec)
    S = [[0.0] * n for _ in range(n)]
    o = 0
    for m, rho in spec:
        for i in range(o, o + m):
            for j in range(o, o + m):
                S[i][j] = s2 * (1.0 if i == j else rho)
        o += m
    return S


def _block_parts(spec, s2):
    out = []
    for m, rho in spec:
        a = (1 + (m - 1) * rho) / m
        out.append((m, s2 * (1 - a), s2 * a))
    return out


def _fill(spec, s2, entry):
    n = sum(m for m, _ in spec)
    M = [[0.0] * n for _ in range(n)]
    o = 0
    for m, d, a in _block_parts(spec, s2):
        for i in range(o, o + m):
            for j in range(o, o + m):
                M[i][j] = entry(m, d, a, i == j)
        o += m
    return M


def _cov_blocks(spec, s2=1.0):
    return _fill(spec, s2, lambda m, d, a, diag: d + a if diag else a)


def _prec_blocks(spec, s2=1.0):
    return _fill(spec, s2, lambda m, d, a, diag: ((1.0 if diag else 0.0) - a / (d + m * a)) / d)


def _logdet_blocks(spec, s2=1.0):
    return sum((m - 1) * math.log(d) + math.log(d + m * a) for m, d, a in _block_parts(spec, s2))


def _sample_cov(rng, T, N, k, noise=0.5):
    """Sample covariance (divisor T - 1) of T days of N returns in percent, k factors, rounded to 1e-6."""
    load = [[rng.uniform(-1, 1) * (2.0 if a == 0 else 1.0) for a in range(k)] for _ in range(N)]
    X = []
    for _ in range(T):
        f = [rng.gauss(0, 1) for _ in range(k)]
        X.append([sum(load[i][a] * f[a] for a in range(k)) + rng.gauss(0, noise + 0.1 * i) for i in range(N)])
    m = [sum(r[j] for r in X) / T for j in range(N)]
    S = [[round(sum((r[i] - m[i]) * (r[j] - m[j]) for r in X) / (T - 1), 6) for j in range(N)] for i in range(N)]
    return [[S[min(i, j)][max(i, j)] for j in range(N)] for i in range(N)]


def tests():
    rng = random.Random(1933)
    F = {"tag": "Follow-up"}
    eq = [(4, 0.3)]
    twins = [(3, 0.5), (3, 0.5)]                     # a repeated top eigenvalue, 2.0 twice
    three = [(4, 0.6), (3, 0.4), (2, 0.8)]
    diag = [[4, 0, 0], [0, 2, 0], [0, 0, 1]]
    t = [
        fn("One factor on equicorrelation", "pca_factor_cov", _blocks(eq), 1, expected=_cov_blocks(eq), **T),
        fn("No factors: just the variances", "pca_factor_cov", [[2, 0.5], [0.5, 1]], 0, expected=[[2.0, 0.0], [0.0, 1.0]], **T),
        fn("Two equal blocks: a repeated top eigenvalue", "pca_factor_cov", _blocks(twins), 2, expected=_cov_blocks(twins), **T),
        fn("A factor that is one asset", "pca_factor_cov", diag, 1, expected=[[4.0, 0, 0], [0, 2.0, 0], [0, 0, 1.0]], **T),
        fn("Precision, one factor on equicorrelation", "pca_factor_precision", _blocks(eq), 1, expected=_prec_blocks(eq), **T),
        fn("Precision, no factors", "pca_factor_precision", [[2, 0.5], [0.5, 1]], 0, expected=[[0.5, 0.0], [0.0, 1.0]], **T),
        fn("Precision: zero specific variance", "pca_factor_precision", diag, 1, expected=None),
        fn("Precision, two equal blocks", "pca_factor_precision", _blocks(twins, 2.5), 2, expected=_prec_blocks(twins, 2.5), **T),
        fn("Ten assets, three factors, a year of data", "pca_factor_cov", _sample_cov(rng, 250, 10, 3), 3, **T),
    ]
    t += [
        fn("Three blocks, scaled", "pca_factor_cov", _blocks(three, 0.04), 3, expected=_cov_blocks(three, 0.04), hidden=True, **T),
        fn("Precision, three blocks, scaled", "pca_factor_precision", _blocks(three, 0.04), 3, expected=_prec_blocks(three, 0.04),
           hidden=True, **T),
        fn("Eight assets, two factors, sixty days", "pca_factor_cov", _sample_cov(rng, 60, 8, 2), 2, hidden=True, **T),
        fn("Precision, eight assets, two factors", "pca_factor_precision", _sample_cov(rng, 60, 8, 2), 2, hidden=True, **T),
        fn("Precision, six assets, five components", "pca_factor_precision", _sample_cov(rng, 100, 6, 3), 5, hidden=True, **T),
        fn("Precision, ten assets, one factor", "pca_factor_precision", _sample_cov(rng, 30, 10, 1), 1, hidden=True, **T),
        fn("Fewer days than assets: singular S, two factors", "pca_factor_precision", _sample_cov(rng, 6, 9, 2), 2, hidden=True, **T),
    ]
    t += [
        fn("Follow-up: log-determinant, equicorrelation", "pca_factor_logdet", _blocks(eq), 1, expected=_logdet_blocks(eq), **F, **T),
        fn("Follow-up: log-determinant, no factors", "pca_factor_logdet", [[2, 0.5], [0.5, 1]], 0, expected=math.log(2), **F, **T),
        fn("Follow-up: log-determinant, zero specific variance", "pca_factor_logdet", diag, 1, expected=None, **F),
        fn("Follow-up: log-determinant, three blocks, scaled", "pca_factor_logdet", _blocks(three, 0.04), 3,
           expected=_logdet_blocks(three, 0.04), **F, **T),
        fn("Follow-up: log-determinant, ten assets, three factors", "pca_factor_logdet", _sample_cov(rng, 250, 10, 3), 3, **F, **T),
        fn("Follow-up: log-determinant, nine assets, six days", "pca_factor_logdet", _sample_cov(rng, 6, 9, 2), 2, hidden=True, **F, **T),
        fn("Follow-up: log-determinant, seven assets, four components", "pca_factor_logdet", _sample_cov(rng, 80, 7, 2), 4,
           hidden=True, **F, **T),
    ]
    return t
