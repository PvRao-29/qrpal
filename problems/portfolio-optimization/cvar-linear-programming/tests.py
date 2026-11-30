import random
from engine.spec import fn

T = {"rtol": 1e-8, "atol": 1e-10}
ONE = [[0.02], [-0.05], [0.01], [-0.03], [0.04]]
SWAP = [[0.02, -0.01], [-0.01, 0.02]]


def _scen(rng, S, specs, digits=4):
    return [[round(rng.gauss(m, s), digits) for m, s in specs] for _ in range(S)]


def tests():
    rng = random.Random(9714)
    A3 = _scen(rng, 20, [(0.01, 0.05), (0.005, 0.02), (0.008, 0.035)])
    t = [
        # losses sorted: 0.05, 0.03, -0.01, -0.02, -0.04
        fn("CVaR: integer tail, k = 2", "portfolio_cvar", [1.0], ONE, 0.6, expected=0.04, **T),
        fn("CVaR: fractional tail, k = 1.5", "portfolio_cvar", [1.0], ONE, 0.7, expected=(0.05 + 0.5 * 0.03) / 1.5, **T),
        fn("CVaR: tail smaller than one scenario", "portfolio_cvar", [1.0], ONE, 0.9, expected=0.05, **T),
        # losses 0.001 and -0.011; k = 1: the worse one
        fn("CVaR: two assets", "portfolio_cvar", [0.3, 0.7], SWAP, 0.5, expected=0.001, **T),
        # max of 0.01 - 0.03 w and -0.02 + 0.03 w is smallest at w = 1/2: a sure gain of 0.5%
        fn("Two mirror-image assets", "min_cvar", SWAP, 0.5, expected={"cvar": -0.005, "weights": [0.5, 0.5]}, **T),
        fn("One asset", "min_cvar", ONE, 0.7, expected={"cvar": (0.05 + 0.5 * 0.03) / 1.5, "weights": [1.0]}, **T),
        fn("A dominated asset is dropped", "min_cvar", [[0.01, 0.02], [-0.04, -0.03], [0.03, 0.035], [-0.02, -0.01]], 0.5,
           expected={"cvar": 0.02, "weights": [0.0, 1.0]}, **T),
        fn("Three assets, 20 scenarios, beta 0.9", "min_cvar", A3, 0.9, **T),
        fn("Three assets, fractional tail (beta 0.93)", "min_cvar", A3, 0.93, **T),
    ]
    t += [
        fn("Three assets, 25 scenarios, beta 0.8", "min_cvar", _scen(rng, 25, [(0.006, 0.03), (0.009, 0.045), (0.003, 0.015)]), 0.8,
           hidden=True, **T),
        fn("Four assets, 10 scenarios", "min_cvar", _scen(rng, 10, [(0.01, 0.04), (0.004, 0.01), (0.007, 0.03), (0.0, 0.02)]), 0.7,
           hidden=True, **T),
        fn("Two assets, 25 scenarios, beta 0.96", "min_cvar", _scen(rng, 25, [(0.01, 0.05), (0.002, 0.01)]), 0.96, hidden=True, **T),
        fn("Three assets with a crash scenario", "min_cvar",
           _scen(rng, 15, [(0.01, 0.02), (0.008, 0.02), (0.005, 0.01)]) + [[-0.3, -0.05, -0.1]], 0.9, hidden=True, **T),
    ]
    Fu = {"tag": "Follow-up"}
    B3 = _scen(random.Random(97141), 20, [(0.012, 0.05), (0.004, 0.015), (0.008, 0.03)])
    mB = [sum(r[i] for r in B3) / 20 for i in range(3)]
    means = [sum(r[i] for r in A3) / 20 for i in range(3)]
    best_mean = max(means)
    w_free = [0.0, 0.6869095816464287, 0.3130904183535713]          # the unconstrained optimum (no target)
    mid = round((best_mean + sum(a * b for a, b in zip(w_free, means))) / 2, 6)
    t += [
        fn("Follow-up: a target that does not bind", "min_cvar_target", A3, 0.9, -0.05, **Fu, **T),
        fn("Follow-up: a binding target", "min_cvar_target", A3, 0.9, mid, **Fu, **T),
        fn("Follow-up: a target above every mean", "min_cvar_target", A3, 0.9, 0.05, expected=None, **Fu),
        fn("Follow-up: target just below the best mean", "min_cvar_target", A3, 0.9, round(best_mean - 1e-5, 8), **Fu, **T),
        # mirror-image assets have equal means 0.005: any target up to 0.005 is free
        fn("Follow-up: mirror-image assets", "min_cvar_target", SWAP, 0.5, 0.005, expected={"cvar": -0.005, "weights": [0.5, 0.5]}, **Fu, **T),
        fn("Follow-up: four assets, binding target", "min_cvar_target",
           _scen(rng, 10, [(0.012, 0.04), (0.004, 0.01), (0.007, 0.03), (0.002, 0.02)]), 0.8, 0.008, hidden=True, **Fu, **T),
        fn("Follow-up: three assets, 20 scenarios, binding", "min_cvar_target", B3, 0.95, round(max(mB) - 0.001, 6),
           hidden=True, **Fu, **T),
    ]
    return t
