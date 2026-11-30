"""Independent oracle for war-of-attrition, in exact fractions.

Part 1: the quitting rate q2 is found from the definition of a mixed equilibrium, without the one-line indifference
formula: against q2, player 1's payoff from the pure plan "stay through round k - 1, quit at round k" is summed
term by term over the rounds; q2 is the rate that makes the plans k = 1 and k = 4 pay the same, located by exact
bisection (the difference is monotone in q2) and then snapped to the exact rational root. The outcome law
(who wins, and the expected cost) comes from first-step analysis solved as a linear equation for the absorbing
chain, not from geometric-series formulas.

Part 2: each round's stage game is solved as a symmetric 2x2 game by support enumeration (pure symmetric profiles
first, then the indifference mixture), backwards. The value and the cost are then recomputed forwards, by summing
over the round in which the game ends and how it ends, which also checks the backward value.

check(): full rent dissipation in Part 1, V1 P(1 wins) + V2 P(2 wins) = expected cost, and the value of the
deadline game is max(0, V/2 - T c) when no round mixes.
"""
from fractions import Fraction as Fr
import random


def _q(x):
    return Fr(repr(x)) if isinstance(x, float) else Fr(x)


def _plan(V, c, q_other, k):
    """Payoff of 'quit at round k' against a rival who quits w.p. q_other each round."""
    total, alive = Fr(0), Fr(1)
    for t in range(1, k):
        total += alive * q_other * V                     # rival quits in round t while I stay: I win
        alive *= (1 - q_other)
        total -= alive * c                               # both stayed in round t: I pay
    return total                                         # quitting at round k itself pays 0


def _rate(V, c):
    lo, hi = Fr(0), Fr(1)
    f = lambda q: _plan(V, c, q, 4) - _plan(V, c, q, 1)
    for _ in range(200):
        m = (lo + hi) / 2
        if f(m) < 0:
            lo = m
        else:
            hi = m
    return ((lo + hi) / 2).limit_denominator(10 ** 30)


def attrition(V1, c1, V2, c2):
    V1, c1, V2, c2 = map(_q, (V1, c1, V2, c2))
    q2, q1 = _rate(V1, c1), _rate(V2, c2)
    # first-step analysis: P1 = (1-q1) q2 + r P1, N = r (1 + N), solved as linear equations
    r = (1 - q1) * (1 - q2)
    p1 = (1 - q1) * q2 / (1 - r)
    p2 = q1 * (1 - q2) / (1 - r)
    n = r / (1 - r)
    return {"quit": [float(q1), float(q2)], "win": [float(p1), float(p2)], "cost": float((c1 + c2) * n)}


def _stage(V, cont):
    """Symmetric equilibrium quit probability of the stage game: stay/stay -> cont, stay/quit -> V, quit -> 0."""
    if cont >= 0:                                        # (stay, stay): no gain from quitting (0 <= cont)
        return Fr(0)
    # (quit, quit) is not an equilibrium (staying would win V > 0); mix: q V + (1 - q) cont = 0
    return -cont / (V - cont)


def deadline_attrition(V, c, rounds):
    V, c = _q(V), _q(c)
    W, qs = V / 2, []
    for _ in range(rounds):
        q = _stage(V, W - c)
        qs.append(q)
        W = q * V + (1 - q) * (W - c) if q == 0 else Fr(0)
    qs.reverse()
    value, cost, reach, paid = Fr(0), Fr(0), Fr(1), Fr(0)    # forward: player 1's payoff by ending round
    for q in qs:
        value += reach * (1 - q) * q * (V - paid)           # I stay, rival quits
        value += reach * q * (-paid)                         # I quit (rival either way)
        reach *= (1 - q) ** 2
        paid += c
        cost += 2 * c * reach
    value += reach * (V / 2 - paid)
    assert value == W, (value, W)
    return {"quit": [float(q) for q in qs], "value": float(value), "cost": float(cost)}


def check(ref):
    rng = random.Random(4)
    fails = []
    for _ in range(50):
        V1, c1, V2, c2 = (round(rng.uniform(0.1, 50), 2) for _ in range(4))
        r = ref["attrition"](V1, c1, V2, c2)
        if abs(V1 * r["win"][0] + V2 * r["win"][1] - r["cost"]) > 1e-9 * (1 + r["cost"]):
            fails.append(f"no full dissipation for {V1, c1, V2, c2}: {r}")
        V, c, T = round(rng.uniform(1, 50), 2), round(rng.uniform(0.1, 5), 2), rng.randint(1, 30)
        d = ref["deadline_attrition"](V, c, T)
        if all(q == 0 for q in d["quit"]) and abs(d["value"] - max(0.0, V / 2 - T * c)) > 1e-9:
            fails.append(f"pure-staying deadline game {V, c, T} should be worth V/2 - Tc: {d['value']}")
    return fails
