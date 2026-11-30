"""The horse race: doubling rates, proportional betting and Kelly's rule with a track take.

Wealth is multiplied by S_i = cash + b_i o_i when horse i wins, so after n races log2 wealth / n -> W(b) =
sum_i p_i log2 S_i, the doubling rate.

Fully invested (cash = 0): W(b) = sum p_i log2(b_i o_i) = sum p_i log2(p_i o_i) - D(p || b). D >= 0 with equality
iff b = p, so proportional betting is optimal and the shortfall of any other bet is D(p || b) bits, whatever the
odds.

With cash (follow-up): maximise sum p_i log(c + b_i o_i) over c + sum b_i = 1, all >= 0. KKT: for a horse that is
backed, p_i o_i / S_i = lambda; for one that is not, p_i o_i / c <= lambda; for cash, sum_i p_i / S_i = lambda if
c > 0. Kelly (1956): sort horses by p_i o_i (expected return per unit bet), descending, and back them while
p_k o_k > R, where R = (1 - sum_{backed} p) / (1 - sum_{backed} 1/o) starts at 1. Then c = R and b_k = p_k - R/o_k.
If sum 1/o_i <= 1 (no track take, or better), cash can be replicated by betting c/o_i on every horse at a cost of
at most c, so it is never needed: c = 0 and b = p (unique when sum 1/o < 1; a convention when it equals 1).

Time O(m log m); space O(m).
"""
import math

LN2 = math.log(2)


def doubling_rate(p, odds, bets):
    cash = 1.0 - math.fsum(bets)
    terms = []
    for pi, oi, bi in zip(p, odds, bets):
        if pi == 0:
            continue
        s = cash + bi * oi
        if s <= 0:
            return None
        terms.append(pi * math.log(s))
    return math.fsum(terms) / LN2


def max_rate_fully_invested(p, odds):
    return math.fsum(pi * math.log(pi * oi) for pi, oi in zip(p, odds) if pi > 0) / LN2


def rate_shortfall(p, odds, bets):
    terms = []
    for pi, bi in zip(p, bets):
        if pi == 0:
            continue
        if bi <= 0:
            return None
        terms.append(pi * math.log(pi / bi))
    return math.fsum(terms) / LN2


def kelly_race(p, odds):
    m = len(p)
    if math.fsum(1 / o for o in odds) <= 1:
        return [0.0] + [float(x) for x in p]
    order = sorted(range(m), key=lambda i: -p[i] * odds[i])
    R, sp, so, backed = 1.0, 0.0, 0.0, []
    for k in order:
        if p[k] * odds[k] <= R or so + 1 / odds[k] >= 1:   # the second test is a guard; it never fires
            break
        sp += p[k]
        so += 1 / odds[k]
        backed.append(k)
        R = (1 - sp) / (1 - so)
    out = [R] + [0.0] * m
    for k in backed:
        out[k + 1] = max(0.0, p[k] - R / odds[k])
    return out
