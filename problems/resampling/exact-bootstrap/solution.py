"""The exact bootstrap: every one of the n^n equally likely resamples, counted rather than listed.

A resample is determined, as far as any symmetric statistic is concerned, by how many times it draws each data
point: a composition c = (c_1, ..., c_n) of n, of which there are C(2n - 1, n) (stars and bars). Composition c
arises from n! / (c_1! ... c_n!) ordered resamples, so it has probability n! / (prod c_j! n^n). Enumerating
compositions instead of ordered resamples turns 9^9 = 387 million cases into 24,310.

The bootstrap distribution of the median has a closed form. Sort the data and treat equal values as distinct by
position. The resample median for odd n = 2m + 1 is at most the k-th smallest point iff at least m + 1 of the n
draws land among the k smallest, each draw doing so with probability k / n independently:
    P(median* <= x_(k)) = P(Binomial(n, k/n) >= m + 1).
Differencing gives P(median* = x_(k)) and the moments in O(n^2) (one binomial tail per k).

Numerics: the data are centred at their mean first (every statistic here is shift-equivariant or invariant), the
variance is a second pass around the bootstrap mean, and each binomial tail is a sum of pmf values built by
recursion from the mode and normalised by their total (lgamma-based pmf values lose ~1e-12 each at n = 1001,
which the differencing of the distribution function then amplifies).

Time O(C(2n-1, n) n) for the enumeration, O(n^2) for the median formula; space O(n).
"""
import math


def distinct_resamples(n):
    return math.comb(2 * n - 1, n)


def _compositions(n):
    """All (c_1..c_n) with sum n, as lists."""
    c = [0] * n

    def rec(i, left):
        if i == n - 1:
            c[i] = left
            yield c
            return
        for k in range(left, -1, -1):
            c[i] = k
            yield from rec(i + 1, left - k)
    yield from rec(0, n)


def _stat_from_counts(vals, c, stat, n):
    if stat == "mean":
        return sum(k * v for k, v in zip(c, vals)) / n
    if stat == "plugin_sd":
        m = sum(k * v for k, v in zip(c, vals)) / n
        return math.sqrt(sum(k * (v - m) ** 2 for k, v in zip(c, vals)) / n)
    if stat == "midrange":
        used = [v for k, v in zip(c, vals) if k]
        return (used[0] + used[-1]) / 2            # vals are sorted
    if stat == "median":
        want = [n // 2] if n % 2 else [n // 2 - 1, n // 2]   # 0-based positions in the sorted resample
        out, seen, j = [], 0, 0
        for k, v in zip(c, vals):
            while j < len(want) and want[j] < seen + k:
                out.append(v)
                j += 1
            seen += k
        return sum(out) / len(out)
    raise ValueError(stat)


def _stat(xs, stat):
    n = len(xs)
    return _stat_from_counts(sorted(xs), [1] * n, stat, n)


def exact_bootstrap(xs, stat):
    n = len(xs)
    shift = math.fsum(xs) / n
    vals = sorted(x - shift for x in xs)
    lf = [math.lgamma(k + 1) for k in range(n + 1)]
    base = lf[n] - n * math.log(n)
    pts = []
    for c in _compositions(n):
        w = math.exp(base - sum(lf[k] for k in c))
        pts.append((w, _stat_from_counts(vals, c, stat, n)))
    mean = math.fsum(w * t for w, t in pts)
    var = math.fsum(w * (t - mean) ** 2 for w, t in pts)
    t0 = _stat(vals, stat)
    return [mean - t0, math.sqrt(max(var, 0.0))]


def _binom_upper(n, p, r):
    """P(Binomial(n, p) >= r). The pmf is built by its ratio recursion outward from the mode (relative error
    ~1e-14 even for n in the thousands) and normalised by its own sum, so no gamma function is needed; lgamma
    values near 6000 would carry absolute errors of 1e-12 into every term."""
    if r <= 0:
        return 1.0
    if r > n:
        return 0.0
    if p >= 1:
        return 1.0
    if p <= 0:
        return 0.0
    q = 1 - p
    mode = min(n, int((n + 1) * p))
    w = [0.0] * (n + 1)
    w[mode] = 1.0
    for j in range(mode, n):
        w[j + 1] = w[j] * (n - j) / (j + 1) * p / q
    for j in range(mode, 0, -1):
        w[j - 1] = w[j] * j / (n - j + 1) * q / p
    return math.fsum(w[r:]) / math.fsum(w)


def bootstrap_median(xs):
    n = len(xs)
    if n % 2 == 0:
        return None
    m = n // 2
    shift = math.fsum(xs) / n
    s = sorted(x - shift for x in xs)
    cdf = [0.0] + [_binom_upper(n, k / n, m + 1) for k in range(1, n + 1)]
    cdf[n] = 1.0
    pmf = [cdf[k] - cdf[k - 1] for k in range(1, n + 1)]
    mean = math.fsum(p * v for p, v in zip(pmf, s))
    var = math.fsum(p * (v - mean) ** 2 for p, v in zip(pmf, s))
    return [mean - s[m], math.sqrt(max(var, 0.0))]
