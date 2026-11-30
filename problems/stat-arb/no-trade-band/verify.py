"""Independent oracle for the no-trade band: brute-force dynamic programming in exact Fractions.

Every input becomes the exact decimal it was written as. Each step evaluates, for every state and every current
position, the value of every target position (O(M^2) per state, no concavity or band structure assumed), and keeps
the maximum. The band is then read off its definition: the positions x for which not trading attains the maximum
exactly. The oracle asserts that this set is an interval, which is the structural claim the reference relies on.
check() runs a few random small problems through the reference and the brute force.
"""
from fractions import Fraction


def _F(x):
    return Fraction(repr(float(x)))


def _brute(P, alphas, gamma, cost, max_pos, horizon):
    S, M = len(alphas), max_pos
    Pf = [[_F(v) for v in row] for row in P]
    a, g, c = [_F(v) for v in alphas], _F(gamma), _F(cost)
    xs = list(range(-M, M + 1))
    V = [[Fraction(0)] * len(xs) for _ in range(S)]
    bands = None
    for _ in range(horizon):
        newV, bands = [], []
        for s in range(S):
            W = [x * a[s] - g * x * x + sum(Pf[s][r] * V[r][x + M] for r in range(S) if Pf[s][r]) for x in xs]
            row, band = [], []
            for i, x in enumerate(xs):
                best = max(W[j] - c * abs(j - i) for j in range(len(xs)))
                row.append(best)
                if W[i] == best:
                    band.append(x)
            assert band == list(range(band[0], band[-1] + 1)), "the no-trade set is not an interval"
            bands.append([band[0], band[-1]])
            newV.append(row)
        V = newV
    return bands, V


def no_trade_bands(P, alphas, gamma, cost, max_pos, horizon):
    return _brute(P, alphas, gamma, cost, max_pos, horizon)[0]


def optimal_value(P, alphas, gamma, cost, max_pos, horizon, s0, x0):
    return float(_brute(P, alphas, gamma, cost, max_pos, horizon)[1][s0][x0 + max_pos])


def check(ref):
    import random
    rng = random.Random(91)
    fails = []
    for trial in range(8):
        S, M, H = rng.randint(1, 4), rng.randint(1, 6), rng.randint(1, 6)
        P = []
        for _ in range(S):
            w = [rng.randint(0, 9) for _ in range(S)]
            if sum(w) == 0:
                w[0] = 1
            row = [round(v / sum(w), 2) for v in w]
            row[-1] = round(1 - sum(row[:-1]), 2)
            P.append(row)
        a = [round(rng.uniform(-1, 1), 2) for _ in range(S)]
        g, c = round(rng.uniform(0.05, 0.5), 2), round(rng.uniform(0, 0.6), 2)
        want = no_trade_bands(P, a, g, c, M, H)
        if ref["no_trade_bands"](P, a, g, c, M, H) != want:
            fails.append(f"bands differ from brute force on a random problem (trial {trial})")
    return fails
