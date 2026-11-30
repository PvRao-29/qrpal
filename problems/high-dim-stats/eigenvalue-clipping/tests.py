import math
import random
from engine.spec import fn

T = {"rtol": 1e-8, "atol": 1e-9}


# ---- block-equicorrelation matrices: a closed form for the clipped answer, independent of any eigen-solver.
# A block of size k with correlation rho has eigenvalue 1 + (k - 1) rho along the block's ones vector and 1 - rho
# (k - 1 times) orthogonal to it inside the block. Blocks do not interact.

def _blocks(spec):
    n = sum(k for k, _ in spec)
    C = [[0.0] * n for _ in range(n)]
    s = 0
    for k, rho in spec:
        for i in range(s, s + k):
            for j in range(s, s + k):
                C[i][j] = 1.0 if i == j else rho
        s += k
    return C


def _clipped_blocks(spec, n_obs, market=False):
    n = sum(k for k, _ in spec)
    tops = [1 + (k - 1) * rho for k, rho in spec]
    s2 = 1 - max(tops + [1 - rho for k, rho in spec if k > 1]) / n if market else 1.0
    edge = s2 * (1 + math.sqrt(n / n_obs)) ** 2
    assert all(abs(x - edge) > 1e-6 for x in tops + [1 - rho for _, rho in spec])
    assert all(1 - rho < edge for k, rho in spec if k > 1)
    signal = [top > edge for top in tops]
    noise_sum = sum((k - 1) * (1 - rho) for k, rho in spec) + sum(top for top, sg in zip(tops, signal) if not sg)
    noise_cnt = n - sum(signal)
    lbar = noise_sum / noise_cnt
    R = [[0.0] * n for _ in range(n)]
    s = 0
    for (k, rho), top, sg in zip(spec, tops, signal):
        r = (top - lbar) / k / (top / k + lbar * (1 - 1 / k)) if sg else 0.0
        for i in range(s, s + k):
            for j in range(s, s + k):
                R[i][j] = 1.0 if i == j else r
        s += k
    return R


def _sample_corr(rng, T, N, loads=(0.7, 0.4), digits=6):
    """Correlation matrix of T simulated days of N returns with two factors, rounded (still unit diagonal)."""
    X = []
    for _ in range(T):
        f, g = rng.gauss(0, 1), rng.gauss(0, 1)
        X.append([loads[0] * f + (loads[1] * g if j % 3 == 0 else 0.0) + rng.gauss(0, 1) for j in range(N)])
    m = [sum(r[j] for r in X) / T for j in range(N)]
    Z = [[r[j] - m[j] for j in range(N)] for r in X]
    s = [math.sqrt(sum(z[j] ** 2 for z in Z)) for j in range(N)]
    return [[1.0 if i == j else round(sum(z[i] * z[j] for z in Z) / (s[i] * s[j]), digits) for j in range(N)] for i in range(N)]


def tests():
    rng = random.Random(1999)
    F = {"tag": "Follow-up"}
    equi_strong = _blocks([(4, 0.5)])
    equi_weak = _blocks([(4, 0.1)])
    mixed = [(4, 0.6), (3, 0.2), (1, 0.0)]
    twins = [(4, 0.6), (4, 0.6), (1, 0.0), (1, 0.0)]
    t = [
        fn("One factor, everything else equal: the signal count", "signal_count", equi_strong, 100, expected=1),
        fn("One factor, everything else equal: nothing to change", "clip_correlation", equi_strong, 100, expected=equi_strong, **T),
        fn("A weak factor hidden in the noise", "signal_count", equi_weak, 10, expected=0),
        fn("A weak factor hidden in the noise: identity", "clip_correlation", equi_weak, 10, expected=_blocks([(1, 0)] * 4), **T),
        fn("Identity stays identity", "clip_correlation", _blocks([(1, 0)] * 3), 5, expected=_blocks([(1, 0)] * 3), **T),
        fn("Rank one: the noise eigenvalues are all zero", "clip_correlation", _blocks([(3, 1.0)]), 30, expected=_blocks([(3, 1.0)]), **T),
        fn("Three blocks: one strong, one weak, one alone", "clip_correlation", _blocks(mixed), 50,
           expected=_clipped_blocks(mixed, 50), **T),
        fn("Three blocks: the signal count", "signal_count", _blocks(mixed), 50, expected=1),
        fn("Sample correlations, 10 assets, 40 days", "clip_correlation", _sample_corr(rng, 40, 10), 40, **T),
    ]
    t += [
        fn("Two equal strong blocks: a repeated signal eigenvalue", "clip_correlation", _blocks(twins), 100,
           expected=_clipped_blocks(twins, 100), **T),
        fn("Two equal strong blocks: the signal count", "signal_count", _blocks(twins), 100, expected=2, hidden=True),
        fn("As many days as assets, y = 1", "clip_correlation", _sample_corr(rng, 10, 10), 10, hidden=True, **T),
        fn("Fewer days than assets: a singular matrix", "clip_correlation", _sample_corr(rng, 6, 9), 6, hidden=True, **T),
        fn("Fewer days than assets: the signal count", "signal_count", _sample_corr(rng, 6, 9), 6, hidden=True),
        fn("Long sample, 8 assets, 400 days", "clip_correlation", _sample_corr(rng, 400, 8), 400, hidden=True, **T),
        fn("Long sample: the signal count", "signal_count", _sample_corr(rng, 400, 8, loads=(0.5, 0.6)), 400, hidden=True),
        fn("Five blocks of mixed strength", "clip_correlation", _blocks([(3, 0.7), (2, 0.3), (2, 0.45), (1, 0), (2, 0.1)]), 60,
           expected=_clipped_blocks([(3, 0.7), (2, 0.3), (2, 0.45), (1, 0), (2, 0.1)], 60), hidden=True, **T),
    ]
    market = [(5, 0.5), (3, 0.3), (2, 0.0)]
    t += [
        fn("Follow-up: market-adjusted edge lets a second block through", "clip_correlation_market", _blocks(market), 40,
           expected=_clipped_blocks(market, 40, market=True), **F, **T),
        fn("Follow-up: the unadjusted edge on the same matrix", "clip_correlation", _blocks(market), 40,
           expected=_clipped_blocks(market, 40), **F, **T),
        fn("Follow-up: one asset", "clip_correlation_market", [[1.0]], 20, expected=[[1.0]], **F, **T),
        fn("Follow-up: sample correlations, 10 assets, 40 days", "clip_correlation_market", _sample_corr(rng, 40, 10, loads=(1.2, 0.5)), 40,
           hidden=True, **F, **T),
        fn("Follow-up: 9 assets, 6 days", "clip_correlation_market", _sample_corr(rng, 6, 9), 6, hidden=True, **F, **T),
    ]
    return t
