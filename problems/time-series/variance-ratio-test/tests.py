import math
import random
from engine.spec import fn

T = {"rtol": 1e-6, "atol": 1e-9}
FU = {"tag": "Follow-up", "rtol": 1e-6, "atol": 1e-9}
ALT = [1, -1, 1, -1]
TREND = [1, 1, 2, 2]
R6 = [0.5, -0.2, 0.3, 0.1, -0.4, 0.6]
MONTH = [0.0042, -0.0113, 0.0057, 0.0021, -0.0254, 0.0189, -0.0071, 0.0033, 0.0102, -0.0048, 0.0065, -0.0017,
         0.0144, 0.0038, -0.0089, -0.0122, 0.0076, 0.0011, 0.0053, -0.0036, 0.0098]


def ar1(rng, n, rho, sd=0.01, digits=6):
    """Seeded returns with lag-1 autocorrelation rho (momentum if rho > 0, reversal if rho < 0)."""
    x, out = 0.0, []
    for _ in range(n):
        x = rho * x + rng.gauss(0, sd)
        out.append(round(x, digits))
    return out


def garch(rng, n, omega=2e-6, alpha=0.1, beta=0.88, digits=6):
    """Uncorrelated but volatility-clustered returns: the null in mean, not in variance."""
    s, out = omega / (1 - alpha - beta), []
    for _ in range(n):
        r = math.sqrt(s) * rng.gauss(0, 1)
        out.append(round(r, digits))
        s = omega + alpha * r * r + beta * s
    return out


def tests():
    rng = random.Random(56)
    walk = ar1(rng, 1000, 0.0)
    mom = ar1(rng, 2000, 0.15)
    rev = ar1(rng, 1500, -0.2)
    clus = garch(rng, 3000)
    short = ar1(rng, 50, 0.1)
    huge = ar1(rng, 250000, 0.05, digits=5)
    return [
        fn("Pure reversal", "variance_ratio", ALT, 2, expected=0.0, **T),
        fn("Trend doubles the variance", "variance_ratio", TREND, 2, expected=2.0, **T),
        fn("Six returns, three-period windows", "variance_ratio", R6, 3, expected=1 / 3, **T),
        fn("k = 1 is always 1", "variance_ratio", R6, 1, expected=1.0, **T),
        fn("A month of daily returns, weekly horizon", "variance_ratio", MONTH, 5, **T),
        fn("Horizon as long as the sample", "variance_ratio", R6, 6, expected=None),
        fn("Constant returns", "variance_ratio", [2, 2, 2, 2, 2], 2, expected=None),
        fn("Random walk, k = 10", "variance_ratio", walk, 10, hidden=True, **T),
        fn("Momentum, k = 5", "variance_ratio", mom, 5, hidden=True, **T),
        fn("Mean reversion, k = 10", "variance_ratio", rev, 10, hidden=True, **T),
        fn("Volatility clustering, k = 20", "variance_ratio", clus, 20, hidden=True, **T),
        fn("Longest horizon allowed", "variance_ratio", short, 49, hidden=True, **T),

        fn("Follow-up: pure reversal", "vr_z_stat", ALT, 2, expected=-2.0, **FU),
        fn("Follow-up: trend", "vr_z_stat", TREND, 2, expected=2.0, **FU),
        fn("Follow-up: six returns", "vr_z_stat", R6, 3, expected=-math.sqrt(1.2), **FU),
        fn("Follow-up: no test at k = 1", "vr_z_stat", R6, 1, expected=None, tag="Follow-up"),
        fn("Follow-up: random walk", "vr_z_stat", walk, 5, hidden=True, **FU),
        fn("Follow-up: momentum", "vr_z_stat", mom, 10, hidden=True, **FU),
        fn("Follow-up: reversal, two periods", "vr_z_stat", rev, 2, hidden=True, **FU),
        fn("Follow-up: volatility clustering", "vr_z_stat", clus, 20, hidden=True, **FU),
        fn("A quarter of a million returns", "variance_ratio", huge, 125000, hidden=True, tag="Stretch", **T),
    ]


def scale(n):
    rng = random.Random(n)
    return fn(f"T={n}", "variance_ratio", [round(rng.gauss(0, 0.01), 6) for _ in range(n)], n // 4)


SCALE = {"sizes": [2000, 4000, 8000, 16000, 32000, 64000], "label": "T = len(returns), k = T / 4"}
