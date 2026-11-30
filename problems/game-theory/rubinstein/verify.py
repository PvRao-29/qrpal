"""Independent oracle for rubinstein, in exact fractions (inputs read as the decimals they are written as).

- finite_bargaining: literal backward induction from the last round, s_T = 1, s_t = 1 - d_responder(t) * s_(t+1),
  in exact fractions for up to 400 rounds and in floats (a contraction, so errors do not grow) beyond.
- rubinstein: no stationarity argument. The finite-horizon shares of player 1 at horizons 1, 3, 5 (exact backward
  induction) approach the limit geometrically, with ratio d1 d2 per two rounds, so one step of Aitken's
  delta-squared extrapolation x5 - (x5 - x3)^2 / (x5 - 2 x3 + x1) returns the infinite-horizon limit exactly.

check(): the reference's finite shares converge to its infinite ones, alternate around them, and satisfy the
"responder is exactly indifferent" condition.
"""
from fractions import Fraction as Fr


def _q(x):
    return Fr(repr(x)) if isinstance(x, float) else Fr(x)


def _backward(d1, d2, rounds, exact=True):
    d = {1: _q(d1), 2: _q(d2)} if exact else {1: float(d1), 2: float(d2)}
    s = Fr(1) if exact else 1.0
    for t in range(rounds - 1, 0, -1):                   # round t proposer: player 1 if t odd
        responder = 2 if t % 2 else 1
        s = 1 - d[responder] * s
    return s


def finite_bargaining(d1, d2, rounds):
    s = _backward(d1, d2, rounds, exact=rounds <= 400)
    return [float(s), float(1 - s)]


def rubinstein(d1, d2):
    x1, x3, x5 = (_backward(d1, d2, T) for T in (1, 3, 5))
    den = x5 - 2 * x3 + x1
    x = x5 if den == 0 else x5 - (x5 - x3) ** 2 / den
    return [float(x), float(1 - x)]


def check(ref):
    fails = []
    for d1, d2 in [(0.9, 0.9), (0.5, 0.8), (0.95, 0.3), (0.99, 0.999)]:
        inf = ref["rubinstein"](d1, d2)[0]
        prev = None
        for T in (2001, 2002, 20001, 20002):
            x = ref["finite_bargaining"](d1, d2, T)[0]
            if T > 10000 and abs(x - inf) > 1e-6:
                fails.append(f"finite share at T={T} ({x}) does not approach the infinite one ({inf}) for {d1}, {d2}")
            if prev is not None and T % 2 == 0 and not (x <= inf + 1e-12 <= prev + 2e-12):
                fails.append(f"odd/even horizons should bracket the limit: {prev}, {x} vs {inf}")
            prev = x
        y = 1 - ref["rubinstein"](d2, d1)[0]            # player 1's share when player 2 proposes first
        if abs((1 - inf) - d2 * ref["rubinstein"](d2, d1)[0]) > 1e-12 or abs(y - d1 * inf) > 1e-12:
            fails.append(f"responder indifference fails for {d1}, {d2}")
    return fails
