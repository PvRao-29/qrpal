import math
import random
from engine.spec import fn

T = {"rtol": 1e-8, "atol": 1e-9}
P2 = {"tag": "Part 2"}
F = {"tag": "Follow-up"}


def _gbm(seed, S0, n, Tm, mu, vol):
    rng = random.Random(seed)
    dt = Tm / n
    out = [S0]
    for _ in range(n):
        out.append(round(out[-1] * math.exp((mu - vol * vol / 2) * dt + vol * math.sqrt(dt) * rng.gauss(0, 1)), 6))
    return out


def tests():
    rng = random.Random(1212)
    C0, D0 = 10.450583572185565, 0.6368306511756191          # the textbook call and its delta
    flat = [100.0] * 11
    p52 = _gbm(1, 100, 52, 1, 0.08, 0.2)
    wild = _gbm(2, 100, 52, 1, 0.0, 0.45)
    calm = _gbm(3, 100, 252, 1, 0.05, 0.08)
    crash = [100, 101, 102, 99, 80, 78, 82, 85, 84, 86, 88]
    t = [
        fn("One step, the stock goes nowhere", "hedge_pnl", [100, 100], 100, 1, 0.05, 0.2,
           expected=(C0 - D0 * 100) * math.exp(0.05) + D0 * 100, **T),
        fn("Never moves, zero rate: keep the premium", "hedge_pnl", flat, 100, 1, 0.0, 0.2,
           expected=7.965567455405804, **T),
        fn("Weekly hedge, realised vol about right", "hedge_pnl", p52, 100, 1, 0.03, 0.2, **T),
        fn("Weekly hedge, realised vol far too high", "hedge_pnl", wild, 100, 1, 0.03, 0.2, **T),
        fn("Daily hedge, a calm year", "hedge_pnl", calm, 105, 1, 0.05, 0.2, **T),
        fn("A crash", "hedge_pnl", crash, 100, 0.25, 0.02, 0.25, **T),
    ]
    for i in range(3):
        n = rng.choice([5, 50, 400])
        vol = round(rng.uniform(0.1, 0.5), 3)
        t.append(fn(f"Random path #{i + 1}", "hedge_pnl", _gbm(100 + i, 100, n, 1, 0.05, vol),
                    round(rng.uniform(80, 125), 1), 1, round(rng.uniform(0, 0.06), 4), round(rng.uniform(0.15, 0.35), 3),
                    hidden=True, **T))
    t += [
        fn("Part 2: one step, no move", "gamma_theta_estimate", [100, 100], 100, 1, 0.05, 0.2, **P2, **T),
        fn("Part 2: weekly path", "gamma_theta_estimate", p52, 100, 1, 0.03, 0.2, **P2, **T),
        fn("Part 2: the wild path loses", "gamma_theta_estimate", wild, 100, 1, 0.03, 0.2, **P2, **T),
        fn("Part 2: the crash", "gamma_theta_estimate", crash, 100, 0.25, 0.02, 0.25, **P2, **T),
    ]
    for i in range(2):
        t.append(fn(f"Part 2: random path #{i + 1}", "gamma_theta_estimate", _gbm(200 + i, 50, 100, 0.5, 0.0, 0.3),
                    round(rng.uniform(40, 60), 1), 0.5, 0.02, 0.3, hidden=True, **P2, **T))
    t += [
        fn("Follow-up: same vols is Part 1", "hedge_pnl_two_vols", p52, 100, 1, 0.03, 0.2, 0.2, **F, **T),
        fn("Follow-up: hedge at the realised vol", "hedge_pnl_two_vols", wild, 100, 1, 0.03, 0.2, 0.45, **F, **T),
        fn("Follow-up: hedge too low", "hedge_pnl_two_vols", calm, 105, 1, 0.05, 0.2, 0.08, **F, **T),
    ]
    for i in range(2):
        t.append(fn(f"Follow-up: random #{i + 1}", "hedge_pnl_two_vols", _gbm(300 + i, 100, 200, 1, 0.0, 0.3),
                    100, 1, 0.02, 0.25, round(rng.uniform(0.15, 0.4), 3), hidden=True, **F, **T))
    return t
