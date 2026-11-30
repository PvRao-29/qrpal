import math
import random
from engine.spec import fn

T = {"rtol": 1e-7, "atol": 1e-10}


def _N(x):
    return 0.5 * math.erfc(-x / math.sqrt(2))


def _call_tv(S, K, Tm, r, q, w):
    """Black-Scholes call with total variance w."""
    sd = math.sqrt(w)
    d1 = (math.log(S / K) + (r - q) * Tm + w / 2) / sd
    return S * math.exp(-q * Tm) * _N(d1) - K * math.exp(-r * Tm) * _N(d1 - sd)


def _grid(ks, ts, f):
    return [[f(k, t) for k in ks] for t in ts]


def tests():
    rng = random.Random(2424)
    ks = [70 + 2 * i for i in range(31)]
    ts = [0.5 + 0.05 * j for j in range(11)]
    inner_k, inner_t = ks[1:-1], ts[1:-1]
    # flat 25% vol with rates and dividends: local vol 0.25 everywhere
    flat = _grid(ks, ts, lambda k, t: _call_tv(100, k, t, 0.03, 0.01, 0.0625 * t))
    # deterministic vol sigma(t) = 0.2 + 0.1 t: total variance int_0^T (0.2 + 0.1 t)^2 dt; local vol = sigma(T)
    W = lambda t: 0.04 * t + 0.02 * t * t + 0.01 * t ** 3 / 3
    term = _grid(ks, ts, lambda k, t: _call_tv(100, k, t, 0.02, 0.0, W(t)))
    # displaced diffusion dS = 0.2 (S + 50) dW, r = q = 0: C(K) = BS(S + 50, K + 50); local vol 0.2 (K + 50)/K
    disp = _grid(ks, ts, lambda k, t: _call_tv(150, k + 50, t, 0.0, 0.0, 0.04 * t))
    uk = sorted({round(100 * math.exp(rng.uniform(-0.3, 0.3)), 2) for _ in range(25)})
    ut = sorted({round(rng.uniform(0.2, 2), 3) for _ in range(9)})
    skew = _grid(uk, ut, lambda k, t: _call_tv(100, k, t, 0.01, 0.0, (0.25 - 0.2 * math.log(k / 100)) ** 2 * t))
    t = [
        fn("Flat vol: local vol is the implied vol", "local_vol_grid", ks, ts, flat, 0.03, 0.01,
           expected=[[0.25] * len(inner_k) for _ in inner_t], rtol=2e-3),
        fn("Flat vol, exactly", "local_vol_grid", ks, ts, flat, 0.03, 0.01, **T),
        fn("Time-dependent vol: local vol is sigma(T)", "local_vol_grid", ks, ts, term, 0.02, 0.0,
           expected=[[0.2 + 0.1 * t] * len(inner_k) for t in inner_t], rtol=2e-3),
        fn("Time-dependent vol, exactly", "local_vol_grid", ks, ts, term, 0.02, 0.0, **T),
        fn("Displaced diffusion: local vol 0.2 (K + 50)/K", "local_vol_grid", ks, ts, disp, 0.0, 0.0,
           expected=[[0.2 * (k + 50) / k for k in inner_k] for _ in inner_t], rtol=2e-3),
        fn("Displaced diffusion, exactly", "local_vol_grid", ks, ts, disp, 0.0, 0.0, **T),
        fn("Smallest grid: one node", "local_vol_grid", [90, 100, 110], [0.5, 1.0, 1.5],
           [[14.0, 7.0, 3.0], [17.0, 10.5, 6.0], [19.0, 13.0, 8.5]], 0.0, 0.0, expected=[[0.06 ** 0.5]], **T),
        fn("Concave prices: no local vol", "local_vol_grid", [90, 100, 110], [0.5, 1.0, 1.5],
           [[14.0, 7.0, 3.0], [17.0, 12.0, 6.0], [19.0, 13.0, 8.5]], 0.0, 0.0, expected=[[None]]),
        fn("Calendar arbitrage: no local vol", "local_vol_grid", [90, 100, 110], [0.5, 1.0, 1.5],
           [[14.0, 7.0, 3.0], [13.0, 6.5, 2.5], [12.0, 6.0, 2.0]], 0.0, 0.0, expected=[[None]]),
        fn("Uneven grids with a skew", "local_vol_grid", uk, ut, skew, 0.01, 0.0, **T),
        fn("Hidden: uneven skewed grid", "local_vol_grid", uk[::2], ut, [row[::2] for row in skew], 0.01, 0.0,
           hidden=True, **T),
        fn("Hidden: displaced diffusion, coarse", "local_vol_grid", ks[::3], ts[::2], [row[::3] for row in disp[::2]],
           0.0, 0.0, hidden=True, **T),
    ]
    return t
