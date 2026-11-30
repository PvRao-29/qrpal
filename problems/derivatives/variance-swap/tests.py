import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
P2 = {"tag": "Part 2"}


def _N(x):
    return 0.5 * math.erfc(-x / math.sqrt(2))


def _strip(F, ks, Tm, r, volf):
    """Black-76-style prices: puts and calls on forward F with a strike-dependent vol."""
    df = math.exp(-r * Tm)
    puts, calls = [], []
    for k in ks:
        v = volf(k)
        sd = v * math.sqrt(Tm)
        d1 = (math.log(F / k) + sd * sd / 2) / sd
        c = df * (F * _N(d1) - k * _N(d1 - sd))
        p = df * (k * _N(-(d1 - sd)) - F * _N(-d1))
        calls.append(c)
        puts.append(p)
    return puts, calls


def tests():
    rng = random.Random(1515)
    flat = [5.0 + 0.5 * i for i in range(500)]
    pf, cf = _strip(100, flat, 1, 0.02, lambda k: 0.2)
    coarse = [50 + 5 * i for i in range(21)]
    pc, cc = _strip(100, coarse, 1, 0.02, lambda k: 0.2)
    skew = [40 + 2 * i for i in range(60)]
    ps, cs = _strip(101.3, skew, 0.5, 0.03, lambda k: 0.25 - 0.3 * math.log(k / 101.3))
    t = [
        fn("Three strikes by hand", "var_swap_strike", [90, 100, 110], [1.0, 4.0, 11.0], [11.0, 4.0, 1.0], 100, 0, 1,
           **T),
        # a dense, wide strip of flat 20% quotes recovers 0.04
        fn("Flat vol: the strip recovers sigma squared", "var_swap_strike", flat, pf, cf, 100, 0.02, 1,
           expected=0.04, rtol=2e-4),
        fn("Flat vol, dense strip, exactly", "var_swap_strike", flat, pf, cf, 100, 0.02, 1, **T),
        fn("Flat vol, coarse and truncated strip", "var_swap_strike", coarse, pc, cc, 100, 0.02, 1, **T),
        fn("Forward between strikes: the correction term", "var_swap_strike", skew, ps, cs, 101.3, 0.03, 0.5, **T),
        fn("Forward exactly on a strike", "var_swap_strike", coarse, *_strip(100, coarse, 1, 0.0, lambda k: 0.3), 100, 0.0,
           1, **T),
    ]
    for i in range(3):
        Fw = round(rng.uniform(50, 200), 2)
        ks = sorted({round(Fw * math.exp(rng.uniform(-1.2, 1.2)), 1) for _ in range(rng.randint(20, 120))})
        if not (ks[0] <= Fw < ks[-1]):
            ks = [round(Fw * 0.5, 1)] + ks + [round(Fw * 2, 1)]
            ks = sorted(set(ks))
        Tm, r = round(rng.uniform(0.05, 2), 3), round(rng.uniform(0, 0.06), 4)
        a, b = rng.uniform(0.15, 0.4), rng.uniform(-0.4, 0.0)
        p, c = _strip(Fw, ks, Tm, r, lambda k: max(0.05, a + b * math.log(k / Fw)))
        t.append(fn(f"Random strip #{i + 1}", "var_swap_strike", ks, p, c, Fw, r, Tm, hidden=True, **T))

    path = [100.0]
    prng = random.Random(15)
    for _ in range(252):
        path.append(round(path[-1] * math.exp(0.25 / math.sqrt(252) * prng.gauss(0, 1)), 4))
    t += [
        # realised variance 126 * (ln 1.01)^2 * 2... two returns of equal size
        fn("Part 2: two days by hand", "var_swap_pnl", [100, 101, 100], 0.04, 1e5, 252,
           expected=1e5 / (2 * 0.2) * (252 / 2 * (math.log(1.01) ** 2 + math.log(100 / 101) ** 2) - 0.04), **P2, **T),
        fn("Part 2: flat market loses the strike", "var_swap_pnl", [50.0] * 21, 0.09, 2e4, 252,
           expected=-2e4 / (2 * 0.3) * 0.09, **P2, **T),
        fn("Part 2: a year at 25% vs a 20% strike", "var_swap_pnl", path, 0.04, 1e5, 252, **P2, **T),
        fn("Part 2: weekly fixings", "var_swap_pnl", path[::5], 0.04, 1e5, 52, **P2, **T),
        fn("Part 2: hidden", "var_swap_pnl", path[:100], 0.0625, 5e4, 252, hidden=True, **P2, **T),
    ]
    return t
