"""Quantile buckets and top-minus-bottom spread portfolios.

Buckets: rank the n present signal values with ties averaged (rank r in 1..n), and put a value in bucket
floor(q (r - 1) / n), 0 = lowest. Tied values share a rank and therefore a bucket. With twice the rank (an integer,
since averages of ranks are halves) the bucket is (q (2r - 2)) // (2n) in exact integer arithmetic.
Spread for a period: among stocks with both a signal and a return, equal-weighted mean return of bucket q - 1
minus that of bucket 0; None if either is empty (fewer stocks than buckets, or ties piling into the middle).
Summary: mean of the non-None spreads and its t-statistic mean / (sd / sqrt(T)) with the sample sd.

Time O(T n log n), space O(n).
"""
import math


def _double_ranks(vals):
    """Twice the average rank of each value (integers)."""
    idx = sorted(range(len(vals)), key=lambda i: vals[i])
    out = [0] * len(vals)
    a = 0
    while a < len(idx):
        b = a
        while b + 1 < len(idx) and vals[idx[b + 1]] == vals[idx[a]]:
            b += 1
        for k in range(a, b + 1):
            out[idx[k]] = a + b + 2          # 2 * ((a + 1 + b + 1) / 2)
        a = b + 1
    return out


def quantile_buckets(signal, q):
    present = [i for i, v in enumerate(signal) if v is not None]
    n = len(present)
    out = [None] * len(signal)
    if n == 0:
        return out
    r2 = _double_ranks([signal[i] for i in present])
    for i, d in zip(present, r2):
        out[i] = (q * (d - 2)) // (2 * n)
    return out


def quantile_spread(signals, returns, q):
    res = []
    for s_t, r_t in zip(signals, returns):
        keep = [i for i in range(len(s_t)) if s_t[i] is not None and r_t[i] is not None]
        b = quantile_buckets([s_t[i] for i in keep], q)
        top = [r_t[i] for i, bk in zip(keep, b) if bk == q - 1]
        bot = [r_t[i] for i, bk in zip(keep, b) if bk == 0]
        res.append(None if not top or not bot else math.fsum(top) / len(top) - math.fsum(bot) / len(bot))
    return res


def spread_summary(signals, returns, q):
    s = [x for x in quantile_spread(signals, returns, q) if x is not None]
    T = len(s)
    if T < 2:
        return None
    m = math.fsum(s) / T
    var = math.fsum((x - m) ** 2 for x in s) / (T - 1)
    if var <= 0:
        return None
    return [m, m / math.sqrt(var / T)]
