"""Independent oracle for the chain checks: every check is done as a portfolio, not as an inequality on prices.

For each kind the oracle builds the dominating portfolio explicitly (options with weights, shares, bonds), checks in
40-digit decimals that its payoff is non-negative at every strike and at points beyond the chain (the payoff is
piecewise linear, so that proves it), and reports a violation when the portfolio's cost today is below zero by more
than the threshold. Butterflies use the weights 1/(K_i - K_{i-1}), -(1/(K_i - K_{i-1}) + 1/(K_{i+1} - K_i)),
1/(K_{i+1} - K_i), whose cost is the slope difference. check() tests that chains of Black-Scholes prices (any
strikes) are clean and that, when the reference reports no butterfly, every non-adjacent triple is convex too."""
import math
import random
from decimal import Decimal, localcontext, Context

CTX = Context(prec=40)
TOL = Decimal("1e-9")


def _check(S, T, r, q, strikes, prices, kind):
    with localcontext(CTX):
        S, T, r, q = map(Decimal, (S, T, r, q))
        K = [Decimal(k) for k in strikes]
        P = [Decimal(p) for p in prices]
        fs, disc = S * (-q * T).exp(), (-r * T).exp()
        opt = (lambda k, x: max(x - k, Decimal(0))) if kind == "call" else (lambda k, x: max(k - x, Decimal(0)))
        grid = [Decimal(0)] + K + [K[-1] * 2 + 1, K[-1] * 4 + 10]
        out = []

        def test(name, i, legs, shares=Decimal(0), bonds=Decimal(0)):
            pay = [sum(w * opt(K[j], x) for j, w in legs) + shares * x + bonds for x in grid]
            assert min(pay) >= -Decimal("1e-20") * (1 + max(abs(v) for v in pay)), (name, i)
            cost = sum(w * P[j] for j, w in legs) + shares * fs + bonds * disc
            if cost < -TOL:
                out.append([name, i])

        one = Decimal(1)
        for i in range(len(K)):
            if kind == "call":
                test("lower", i, [(i, one)]) if fs - K[i] * disc <= 0 else test("lower", i, [(i, one)], -one, K[i])
                test("upper", i, [(i, -one)], one)
            else:
                test("lower", i, [(i, one)]) if K[i] * disc - fs <= 0 else test("lower", i, [(i, one)], one, -K[i])
                test("upper", i, [(i, -one)], Decimal(0), K[i])
        for i in range(len(K) - 1):
            lo, hi = (i, i + 1) if kind == "call" else (i + 1, i)
            test("spread", i, [(lo, one), (hi, -one)])
            test("spread-bound", i, [(lo, -one), (hi, one)], Decimal(0), K[i + 1] - K[i])
        for i in range(1, len(K) - 1):
            a, b = one / (K[i] - K[i - 1]), one / (K[i + 1] - K[i])
            test("butterfly", i, [(i - 1, a), (i, -(a + b)), (i + 1, b)])
        return out


def call_violations(S, T, r, q, strikes, calls):
    return _check(S, T, r, q, strikes, calls, "call")


def put_violations(S, T, r, q, strikes, puts):
    return _check(S, T, r, q, strikes, puts, "put")


def check(ref):
    fails, rng = [], random.Random(9)
    N = lambda x: 0.5 * math.erfc(-x / math.sqrt(2))
    for _ in range(40):
        S, T, r, q, v = rng.uniform(50, 150), rng.uniform(0.1, 2), rng.uniform(0, 0.08), rng.uniform(0, 0.04), rng.uniform(0.1, 0.6)
        ks = sorted(rng.uniform(0.5, 1.8) * S for _ in range(rng.randint(3, 30)))
        sd = v * math.sqrt(T)
        cs = [S * math.exp(-q * T) * N((math.log(S / k) + (r - q + v * v / 2) * T) / sd)
              - k * math.exp(-r * T) * N((math.log(S / k) + (r - q - v * v / 2) * T) / sd) for k in ks]
        if ref["call_violations"](S, T, r, q, ks, cs):
            fails.append(f"Black-Scholes chain reported as violating: {ref['call_violations'](S, T, r, q, ks, cs)}")
        cs2 = [c + rng.uniform(-0.3, 0.3) for c in cs]
        if not any(k == "butterfly" for k, _ in ref["call_violations"](S, T, r, q, ks, cs2)):
            for a in range(len(ks)):
                for b in range(a + 1, len(ks)):
                    for c in range(b + 1, len(ks)):
                        sl = (cs2[b] - cs2[a]) / (ks[b] - ks[a])
                        sr = (cs2[c] - cs2[b]) / (ks[c] - ks[b])
                        if sl - sr > 1e-6:
                            fails.append("no adjacent butterfly reported but a wider one is negative")
    return fails[:5]
