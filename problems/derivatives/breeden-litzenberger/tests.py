import math
import random
from engine.spec import fn

T = {"rtol": 1e-7, "atol": 1e-10}
L = {"rtol": 2e-3, "atol": 1e-6}        # finite-difference error against the exact lognormal answer
F = {"tag": "Follow-up"}
P2 = {"tag": "Part 2"}


def _N(x):
    return 0.5 * math.erfc(-x / math.sqrt(2))


def _calls(S, ks, Tm, r, v):
    sd = v * math.sqrt(Tm)
    out = []
    for k in ks:
        d1 = (math.log(S / k) + (r + v * v / 2) * Tm) / sd
        out.append(S * _N(d1) - k * math.exp(-r * Tm) * _N(d1 - sd))
    return out


def _lognormal(S, ks, Tm, r, v):
    sd = v * math.sqrt(Tm)
    dens, tail = [], []
    for k in ks:
        d2 = (math.log(S / k) + (r - v * v / 2) * Tm) / sd
        dens.append(math.exp(-d2 * d2 / 2) / math.sqrt(2 * math.pi) / (k * sd))
        tail.append(_N(d2))
    return dens, tail


def tests():
    rng = random.Random(1414)
    ks = [80 + i for i in range(41)]
    cs = _calls(100, ks, 1, 0.05, 0.2)
    dens, tail = _lognormal(100, ks[1:-1], 1, 0.05, 0.2)
    uneven = sorted({round(100 * math.exp(rng.uniform(-0.5, 0.5)), 2) for _ in range(30)})
    cu = [round(c, 8) for c in _calls(100, uneven, 0.5, 0.03, 0.3)]
    t = [
        fn("Three quotes by hand", "rn_density", [90, 100, 110], [12.0, 5.0, 1.0], 0, 1, expected=[0.03], **T),
        fn("Uneven strikes", "rn_density", [80, 100, 105], [22.0, 6.0, 4.0], 0.05, 2, **T),
        fn("Too few strikes", "rn_density", [90, 100], [12.0, 5.0], 0, 1, expected=[], **T),
        fn("A negative density: concave quotes", "rn_density", [90, 100, 110], [12.0, 7.0, 1.0], 0, 1,
           expected=[-0.01], **T),
        fn("Lognormal check: matches the exact density", "rn_density", ks, cs, 0.05, 1, expected=dens, **L),
        fn("Black-Scholes quotes, exactly", "rn_density", ks, cs, 0.05, 1, **T),
        fn("Uneven Black-Scholes quotes", "rn_density", uneven, cu, 0.03, 0.5, **T),
        fn("Hidden: random uneven grid", "rn_density",
           *(lambda k: [k, [round(c, 8) for c in _calls(50, k, 2, 0.01, 0.45)], 0.01, 2])(
               sorted({round(50 * math.exp(rng.uniform(-1, 1)), 3) for _ in range(60)})), hidden=True, **T),
        fn("Part 2: tail by hand", "rn_tail", [90, 100, 110], [12.0, 5.0, 1.0], 0, 1, expected=[0.55], **P2, **T),
        fn("Part 2: tail, uneven strikes", "rn_tail", [80, 100, 105], [22.0, 6.0, 4.0], 0.05, 2, **P2, **T),
        fn("Part 2: lognormal check", "rn_tail", ks, cs, 0.05, 1, expected=tail, **P2, **L),
        fn("Part 2: uneven Black-Scholes quotes", "rn_tail", uneven, cu, 0.03, 0.5, **P2, **T),
        fn("Part 2: hidden grid", "rn_tail", uneven[::2], cu[::2], 0.03, 0.5, hidden=True, **P2, **T),
    ]
    wide = [10.0 + i for i in range(400)]
    cw = _calls(100, wide, 1, 0.0, 0.25)
    t += [
        fn("Follow-up: the strip prices a bond", "price_payoff", wide, cw, 0.0, 1, [1.0] * 398, expected=1.0, rtol=1e-4,
           **F),
        fn("Follow-up: the strip prices the forward", "price_payoff", wide, cw, 0.0, 1, wide[1:-1], expected=100.0,
           rtol=1e-4, **F),
        fn("Follow-up: a put from calls", "price_payoff", ks, cs, 0.05, 1, [max(95 - k, 0) for k in ks[1:-1]], **F, **T),
        fn("Follow-up: hidden payoff", "price_payoff", uneven, cu, 0.03, 0.5, [math.sin(k / 10) for k in uneven[1:-1]],
           hidden=True, **F, **T),
    ]
    return t
