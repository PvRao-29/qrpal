"""Independent oracle for market-on-a-sum: distributions, not moment formulas.

- dice: the exact distribution of the total by repeated convolution, then its mean and sd (40-digit square root);
- random sums: condition on a concrete two-point count N = mean_n +- sqrt(var_n) (probability 1/2 each) and average
  E[S | N] = N mean_x and Var(S | N) = N var_x over it (law of total variance on an explicit distribution);
- cards: enumerate every set of n_unknown unseen cards (equally likely without replacement) and take the exact mean
  and variance of the final total, when there are at most 300000 such sets.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from itertools import combinations
from math import comb


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _sqrt(fr):
    with localcontext() as c:
        c.prec = 40
        return float(D(fr.numerator).sqrt() / D(fr.denominator).sqrt())


def _dice(n, sides):
    dist = {0: F(1)}
    for _ in range(n):
        nd = {}
        for t, p in dist.items():
            for f in range(1, sides + 1):
                nd[t + f] = nd.get(t + f, F(0)) + p / sides
        dist = nd
    mean = sum(t * p for t, p in dist.items())
    return mean, sum((t - mean) ** 2 * p for t, p in dist.items())


def sum_stats(n, sides):
    mean, var = _dice(n, sides)
    return [float(mean), _sqrt(var)]


def quote(n, sides, z):
    mean, var = _dice(n, sides)
    with localcontext() as c:
        c.prec = 40
        sd = D(var.numerator).sqrt() / D(var.denominator).sqrt()
        m, zz = D(mean.numerator) / D(mean.denominator), D(repr(float(z)))
        return [float(m - zz * sd), float(m + zz * sd)]


def random_sum_stats(mean_n, var_n, mean_x, var_x):
    with localcontext() as c:
        c.prec = 50
        mn, vn, mx, vx = (D(repr(float(v))) for v in (mean_n, var_n, mean_x, var_x))
        pts = [mn + vn.sqrt(), mn - vn.sqrt()]
        cond_mean = [k * mx for k in pts]
        mean = sum(cond_mean) / 2
        var = sum(k * vx for k in pts) / 2 + sum((cm - mean) ** 2 for cm in cond_mean) / 2
        return [float(mean), float(var)]


def fair_value(deck, known, n_unknown):
    rest = list(deck)
    for card in known:
        rest.remove(card)
    base = sum((_q(c) for c in known), F(0))
    totals = [sum((_q(c) for c in combo), F(0)) for combo in combinations(rest, n_unknown)]
    mean = sum(totals, F(0)) / len(totals)
    var = sum(((t - mean) ** 2 for t in totals), F(0)) / len(totals)
    return [float(base + mean), _sqrt(var)]


def covers(t):
    a = t["args"]
    if t["call"] in ("sum_stats", "quote"):
        return a[0] * a[1] <= 3000
    if t["call"] == "fair_value":
        m = len(a[0]) - len(a[1])
        return comb(m, a[2]) <= 300000
    return True
