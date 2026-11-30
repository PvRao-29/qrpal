import math
import random
from statistics import NormalDist
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
C = {"rtol": 3e-3}
P2 = {"tag": "Part 2"}
F = {"tag": "Follow-up"}


def _normals(seed, m):
    rng = random.Random(seed)
    return [round(rng.gauss(0, 1), 8) for _ in range(m)]


def tests():
    strat = [NormalDist().inv_cdf((i + 0.5) / 20000) for i in range(20000)]
    z = _normals(1, 2000)
    zh = _normals(2, 3000)
    phi01 = math.exp(-0.005) / math.sqrt(2 * math.pi)            # phi(0.1)
    A = (100, 100, 1, 0, 0, 0.2)                                   # Phi(0.1) delta, 100 phi(0.1) vega
    B = (80, 90, 0.5, 0.03, 0.01, 0.35)
    t = [
        fn("Two paths, pathwise", "mc_delta", *A, [0.0, 1.0], "pathwise", **T),
        fn("Two paths, likelihood ratio", "mc_delta", *A, [0.0, 1.0], "lr", **T),
        fn("2000 paths, pathwise delta", "mc_delta", *B, z, "pathwise", **T),
        fn("2000 paths, LR delta", "mc_delta", *B, z, "lr", **T),
        fn("2000 paths, pathwise vega", "mc_vega", *B, z, "pathwise", **T),
        fn("2000 paths, LR vega", "mc_vega", *B, z, "lr", **T),
        fn("Convergence: pathwise delta", "mc_delta", *A, strat, "pathwise", expected=0.539827837277029, hidden=True, **C),
        fn("Convergence: LR delta", "mc_delta", *A, strat, "lr", expected=0.539827837277029, hidden=True, **C),
        fn("Convergence: pathwise vega", "mc_vega", *A, strat, "pathwise", expected=100 * phi01, hidden=True, **C),
        fn("Convergence: LR vega", "mc_vega", *A, strat, "lr", expected=100 * phi01, hidden=True, **C),
        fn("Hidden: deep out of the money, LR vega", "mc_vega", 100, 150, 0.25, 0.02, 0, 0.3, zh, "lr", hidden=True, **T),
        fn("Hidden: in the money, pathwise delta", "mc_delta", 100, 70, 2, 0.05, 0.02, 0.25, zh, "pathwise", hidden=True, **T),
        fn("Part 2: stderr, pathwise delta", "mc_stderr", *B, z, "delta", "pathwise", **P2, **T),
        fn("Part 2: stderr, LR delta", "mc_stderr", *B, z, "delta", "lr", **P2, **T),
        fn("Part 2: stderr, pathwise vega", "mc_stderr", *B, z, "vega", "pathwise", **P2, **T),
        fn("Part 2: stderr, LR vega, short dated", "mc_stderr", 100, 100, 0.05, 0.0, 0.0, 0.1, z, "vega", "lr", **P2, **T),
        fn("Part 2: hidden", "mc_stderr", 100, 120, 1, 0.01, 0.0, 0.4, zh, "delta", "lr", hidden=True, **P2, **T),
        fn("Follow-up: digital delta, 2000 paths", "digital_delta", *B, z, **F, **T),
        fn("Follow-up: convergence of the digital delta", "digital_delta", *A, strat, expected=phi01 / 20,
           hidden=True, **F, **C),
        fn("Follow-up: hidden digital", "digital_delta", 100, 95, 0.5, 0.02, 0.0, 0.3, zh, hidden=True, **F, **T),
    ]
    return t
