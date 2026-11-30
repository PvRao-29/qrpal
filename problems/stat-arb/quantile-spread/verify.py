"""Independent oracle for quantile spreads, by counting and exact fractions.

A value's average rank is 1 + (number of present values below it) + (number of other values equal to it) / 2,
counted directly (no sort), and its bucket is the exact floor of q (r - 1) / n as a Fraction. Bucket means, spreads,
their mean and sample variance are exact; only the t-statistic's square root is a decimal. check() tests on the
reference that buckets are monotone in the signal, that tied values always share a bucket, and that every bucket
gets floor(n/q) or ceil(n/q) names when there are no ties.
"""
import math
from decimal import Decimal as D, localcontext
from fractions import Fraction


def _F(x):
    return Fraction(repr(float(x)))


def quantile_buckets(signal, q):
    pres = [_F(v) for v in signal if v is not None]
    n = len(pres)
    out = []
    for v in signal:
        if v is None:
            out.append(None)
            continue
        x = _F(v)
        r = 1 + sum(1 for u in pres if u < x) + Fraction(sum(1 for u in pres if u == x) - 1, 2)
        out.append(math.floor(q * (r - 1) / n))
    return out


def _spreads(signals, returns, q):
    res = []
    for s_t, r_t in zip(signals, returns):
        keep = [i for i in range(len(s_t)) if s_t[i] is not None and r_t[i] is not None]
        b = quantile_buckets([s_t[i] for i in keep], q)
        top = [_F(r_t[i]) for i, bk in zip(keep, b) if bk == q - 1]
        bot = [_F(r_t[i]) for i, bk in zip(keep, b) if bk == 0]
        res.append(None if not top or not bot else sum(top) / len(top) - sum(bot) / len(bot))
    return res


def quantile_spread(signals, returns, q):
    return [None if x is None else float(x) for x in _spreads(signals, returns, q)]


def spread_summary(signals, returns, q):
    s = [x for x in _spreads(signals, returns, q) if x is not None]
    T = len(s)
    if T < 2:
        return None
    m = sum(s) / T
    var = sum((x - m) ** 2 for x in s) / (T - 1)
    if var == 0:
        return None
    with localcontext() as c:
        c.prec = 50
        t2 = m * m * T / var
        t = (D(t2.numerator) / D(t2.denominator)).sqrt()
    return [float(m), float(t if m >= 0 else -t)]


def check(ref):
    import random
    rng = random.Random(41)
    fails = []
    for trial in range(40):
        n, q = rng.randint(1, 60), rng.randint(2, 10)
        vals = [round(rng.gauss(0, 1), rng.choice([0, 1, 4])) for _ in range(n)]
        b = ref["quantile_buckets"](vals, q)
        for i in range(n):
            for j in range(n):
                if vals[i] < vals[j] and b[i] > b[j]:
                    fails.append(f"buckets are not monotone (trial {trial})")
                if vals[i] == vals[j] and b[i] != b[j]:
                    fails.append(f"tied values in different buckets (trial {trial})")
        if len(set(vals)) == n:
            sizes = [b.count(k) for k in range(q)]
            if any(s not in (n // q, -(-n // q)) for s in sizes):
                fails.append(f"bucket sizes {sizes} for n={n}, q={q} (trial {trial})")
    return sorted(set(fails))
