"""Independent oracle for the horse race: numerical maximisation in 40-digit decimals, no closed forms.

- doubling_rate: the definition, sum p_i log2(cash + b_i o_i), in decimals.
- max_rate_fully_invested: maximises sum p_i ln(b_i o_i) over the simplex by water-filling: for a multiplier
  lambda the best bets are b_i = max(0, p_i / lambda) and lambda is found by bisection so that they sum to 1. Then
  the doubling rate of those bets. (No use of "b = p".)
- rate_shortfall: that maximum minus the doubling rate of the given bets, both in decimals.
- kelly_race: a nested search instead of Kelly's sorting rule. For a fixed cash amount c the best horse bets are
  b_i = max(0, p_i / lambda - c / o_i), with lambda found by bisection so that they spend 1 - c. The value V(c)
  is concave and, by the envelope theorem, V'(c) = sum_i p_i / S_i - lambda; c is found by bisection on the sign
  of V'. Cash is 0 if V'(0) <= 0 and 1 if no horse has p_i o_i > 1.

check() tests properties on the reference: the doubling rate of the Kelly allocation is never below that of
proportional betting or of any random allocation, the shortfall equals the difference of the two rates, and the
shortfall does not depend on the odds.
"""
import math
from decimal import Decimal as D, getcontext

getcontext().prec = 40
LN2 = D(2).ln()
EPS = D("1e-30")


def _d(x):
    return D(x)


def doubling_rate(p, odds, bets):
    P, O, B = [_d(x) for x in p], [_d(x) for x in odds], [_d(x) for x in bets]
    cash = 1 - sum(B)
    tot = D(0)
    for pi, oi, bi in zip(P, O, B):
        if pi == 0:
            continue
        s = cash + bi * oi
        if s <= 0:
            return None
        tot += pi * s.ln()
    return float(tot / LN2)


def _bets(P, O, c, budget):
    """Best horse bets with cash c and the given budget: (bets, lambda)."""
    if budget <= 0:
        return [D(0)] * len(P), None
    f = lambda lam: sum(max(D(0), pi / lam - c / oi) for pi, oi in zip(P, O))
    lo, hi = D("1e-30"), max(pi * oi for pi, oi in zip(P, O)) / c if c > 0 else D(10) ** 6
    for _ in range(200):
        mid = (lo * hi).sqrt()
        if f(mid) > budget:
            lo = mid
        else:
            hi = mid
    lam = (lo + hi) / 2
    return [max(D(0), pi / lam - c / oi) for pi, oi in zip(P, O)], lam


def _max_full(p, odds):
    P, O = [_d(x) for x in p], [_d(x) for x in odds]
    b, _ = _bets(P, O, D(0), D(1))
    return sum(pi * (bi * oi).ln() for pi, bi, oi in zip(P, b, O) if pi > 0) / LN2


def max_rate_fully_invested(p, odds):
    return float(_max_full(p, odds))


def rate_shortfall(p, odds, bets):
    if any(pi > 0 and bi <= 0 for pi, bi in zip(p, bets)):
        return None
    P, O, B = [_d(x) for x in p], [_d(x) for x in odds], [_d(x) for x in bets]
    cash = 1 - sum(B)
    w = sum(pi * (cash + bi * oi).ln() for pi, bi, oi in zip(P, B, O) if pi > 0) / LN2
    return float(_max_full(p, odds) - w)


def kelly_race(p, odds):
    P, O = [_d(x) for x in p], [_d(x) for x in odds]

    def slope(c):
        b, lam = _bets(P, O, c, 1 - c)
        return sum(pi / (c + bi * oi) for pi, bi, oi in zip(P, b, O) if pi > 0) - lam, b

    if sum(1 / oi for oi in O) <= 1 + EPS:          # V'(0) = sum 1/o - 1 <= 0
        c = D(0)
    elif max(pi * oi for pi, oi in zip(P, O)) <= 1:
        c = D(1)
    else:
        lo, hi = D("1e-35"), 1 - D("1e-35")
        for _ in range(130):
            mid = (lo + hi) / 2
            if slope(mid)[0] > 0:
                lo = mid
            else:
                hi = mid
        c = (lo + hi) / 2
    if c == 0:
        b, _ = _bets(P, O, D(0), D(1))
    elif c == 1:
        b = [D(0)] * len(P)
    else:
        b = slope(c)[1]
    return [float(c)] + [float(x) for x in b]


TOLERANCE = {"rtol": 1e-9, "atol": 1e-11}


def check(ref):
    import random
    rng = random.Random(4)
    fails = []
    for _ in range(150):
        m = rng.randint(2, 7)
        w = [rng.random() + 0.01 for _ in range(m)]
        p = [x / sum(w) for x in w]
        q = [rng.random() + 0.05 for _ in range(m)]
        take = rng.choice([0.0, 0.05, 0.2, -0.05])
        odds = [(1 - take) * sum(q) / x for x in q]
        k = ref["kelly_race"](p, odds)
        wk = ref["doubling_rate"](p, odds, k[1:])
        wp = ref["doubling_rate"](p, odds, p)
        if wk < wp - 1e-12:
            fails.append(f"Kelly allocation grows slower than proportional betting: {wk} < {wp}")
        for _ in range(5):
            r = [rng.random() for _ in range(m + 1)]
            r = [x / sum(r) for x in r]
            wr = ref["doubling_rate"](p, odds, r[1:])
            if wr is not None and wr > wk + 1e-12:
                fails.append(f"a random allocation beats Kelly: {wr} > {wk}")
        b = [rng.random() + 0.01 for _ in range(m)]
        b = [x / sum(b) for x in b]
        sf = ref["rate_shortfall"](p, odds, b)
        diff = ref["max_rate_fully_invested"](p, odds) - ref["doubling_rate"](p, odds, b)
        if not math.isclose(sf, diff, rel_tol=1e-7, abs_tol=1e-12):
            fails.append(f"shortfall {sf} != max - rate = {diff}")
        odds2 = [o * rng.uniform(0.5, 2) for o in odds]
        if not math.isclose(sf, ref["rate_shortfall"](p, odds2, b), rel_tol=1e-12, abs_tol=1e-15):
            fails.append("the shortfall depends on the odds")
    return fails
