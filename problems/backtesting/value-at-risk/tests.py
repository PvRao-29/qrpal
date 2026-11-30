import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}
G = {"tag": "Follow-up", "rtol": 1e-6}

EX = [0.02, -0.05, 0.01, -0.01, 0.03, -0.08, 0.0, 0.01, -0.02, 0.04]
# two books with the same nine best days and the same 90% VaR; only the worst day differs
MILD = [0.01, 0.02, -0.01, 0.0, 0.01, -0.02, 0.015, 0.005, -0.05, -0.06]
WILD = [0.01, 0.02, -0.01, 0.0, 0.01, -0.02, 0.015, 0.005, -0.05, -0.60]
# two bonds over the same 20 scenarios: each pays 1% unless it defaults (-10%); they default in different scenarios
BOND_A = [-0.10, -0.10] + [0.01] * 18
BOND_B = [0.01, 0.01, -0.10, -0.10] + [0.01] * 16
BOTH = [round(a + b, 2) for a, b in zip(BOND_A, BOND_B)]


def _returns(rng, n, mu, sd, jump):
    out = []
    for _ in range(n):
        r = rng.gauss(mu, sd)
        if rng.random() < jump:
            r -= abs(rng.gauss(0.0, 5 * sd))
        out.append(round(r, 4) + 0.0)
    return out


def tests():
    rng = random.Random(505)
    t = [
        fn("Statement example: VaR at 80%", "historical_var", EX, 0.8, expected=0.02, **T),
        fn("Statement example: CVaR at 80%", "historical_cvar", EX, 0.8, expected=0.05, **T),
        fn("Statement example: VaR at 90%", "historical_var", EX, 0.9, expected=0.05, **T),
        fn("Statement example: CVaR at 90%", "historical_cvar", EX, 0.9, expected=0.065, **T),
        fn("Statement example: VaR at 95% is the worst loss", "historical_var", EX, 0.95, expected=0.08, **T),
        fn("A low level can give a negative VaR (a gain)", "historical_var", EX, 0.3, expected=-0.02, **T),
        fn("One return", "historical_var", [-0.03], 0.99, expected=0.03, **T),
        fn("No returns: VaR", "historical_var", [], 0.95, expected=None),
        fn("No returns: CVaR", "historical_cvar", [], 0.95, expected=None),
        # sorted losses 0, 0.01, 0.02, 0.02, 0.02, 0.05; k = ceil(3.6) = 4
        fn("Ties: VaR", "historical_var", [-0.02, 0.0, -0.05, -0.02, -0.01, -0.02], 0.6, expected=0.02, **T),
        fn("Ties: CVaR takes positions 4 to 6 only", "historical_cvar", [-0.02, 0.0, -0.05, -0.02, -0.01, -0.02], 0.6,
           expected=0.03, **T),
        fn("Same VaR, mild tail: VaR", "historical_var", MILD, 0.9, expected=0.05, **T),
        fn("Same VaR, wild tail: VaR", "historical_var", WILD, 0.9, expected=0.05, **T),
        fn("Same VaR, mild tail: CVaR", "historical_cvar", MILD, 0.9, expected=0.055, **T),
        fn("Same VaR, wild tail: CVaR", "historical_cvar", WILD, 0.9, expected=0.325, **T),
        fn("Bond A alone: VaR at 90% (bond B alone is the same)", "historical_var", BOND_A, 0.9, expected=-0.01, **T),
        fn("Both bonds: VaR at 90% is more than the sum", "historical_var", BOTH, 0.9, expected=0.09, **T),
        fn("Bond A alone: CVaR at 90%", "historical_cvar", BOND_A, 0.9, expected=0.19 / 3, **T),
        fn("Both bonds: CVaR at 90% is less than the sum", "historical_cvar", BOTH, 0.9, expected=0.09, **T),
    ]
    for i, (n, level) in enumerate([(50, 0.9), (250, 0.95), (1000, 0.99), (37, 0.975)]):
        r = _returns(rng, n, 0.0005, 0.012, 0.03)
        t.append(fn(f"Random returns #{i + 1}: VaR", "historical_var", r, level, hidden=True, **T))
        t.append(fn(f"Random returns #{i + 1}: CVaR", "historical_cvar", r, level, hidden=True, **T))
    ties = [round(rng.choice([-0.03, -0.02, -0.01, 0.0, 0.01, 0.02]), 2) for _ in range(40)]
    t.append(fn("Many ties: VaR", "historical_var", ties, 0.85, hidden=True, **T))
    t.append(fn("Many ties: CVaR", "historical_cvar", ties, 0.85, hidden=True, **T))

    t += [
        fn("Follow-up: normal VaR at 95%", "normal_var", 0.001, 0.02, 1.645, expected=0.0319, **F),
        fn("Follow-up: standard normal VaR is z", "normal_var", 0.0, 1.0, 2.326, expected=2.326, **F),
        fn("Follow-up: a large mean makes VaR negative", "normal_var", 0.05, 0.01, 1.645, expected=-0.03355, **F),
        # E[Z | Z >= 0] = sqrt(2 / pi)
        fn("Follow-up: upper half of a standard normal", "normal_cvar", 0.0, 1.0, 0.5, expected=math.sqrt(2 / math.pi),
           **G),
        # phi(z) / (1 - level), checked by numerical integration of the tail
        fn("Follow-up: standard normal CVaR at 95%", "normal_cvar", 0.0, 1.0, 0.95, expected=2.062712807507, **G),
        fn("Follow-up: standard normal CVaR at 99%", "normal_cvar", 0.0, 1.0, 0.99, expected=2.665214220346, **G),
        fn("Follow-up: daily returns, CVaR at 97.5%", "normal_cvar", 0.0005, 0.012, 0.975,
           expected=0.012 * 2.3378027922014 - 0.0005, **G),
    ]
    for i in range(2):
        t.append(fn(f"Follow-up: random normal VaR #{i + 1}", "normal_var", round(rng.uniform(-0.002, 0.003), 4),
                    round(rng.uniform(0.005, 0.04), 4), round(rng.uniform(1.0, 3.1), 3), hidden=True, **F))
    for i, level in enumerate([0.9, 0.99, 0.999, 0.8]):
        t.append(fn(f"Follow-up: random normal CVaR #{i + 1}", "normal_cvar", round(rng.uniform(-0.002, 0.003), 4),
                    round(rng.uniform(0.005, 0.04), 4), level, hidden=True, **G))
    return t
