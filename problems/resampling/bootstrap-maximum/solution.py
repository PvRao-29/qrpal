"""The bootstrap of a sample maximum, and why it fails.

Atom. The resample maximum equals the sample maximum unless every one of the n draws misses the c copies of it:
    P*(max* = max) = 1 - (1 - c/n)^n  ->  1 - e^(-c)   (1 - 1/e = 0.632 for a unique maximum).
For large n, (1 - c/n)^n must be exp(n log1p(-c/n)) and the answer -expm1 of that: 1 - c/n rounds in floating
point, and raising the rounded value to the power n multiplies its relative error by n.

Exact moments. With the data sorted and F_k = #{x <= x_(k)} / n, P*(max* <= x_(k)) = F_k^n, so the bootstrap law of
max* puts mass F_k^n - F_(k-1)^n on each distinct value. Work with the gaps g = max - x >= 0 (shift invariance)
so the variance is formed from small numbers in two passes.

m-out-of-n. Resampling only m points: P*(max*_m = max) = 1 - (1 - 1/n)^m. It is at most `target` iff
m <= log(1 - target) / log(1 - 1/n) = log1p(-target) / log1p(-1/n), so the answer is the floor of that ratio (None
if even m = 1, atom 1/n, is too much).

Basic interval for theta when the data are U(0, theta). Its upper end is 2 x_(n) - Q(alpha/2), where Q(q) =
x_(n - j) with j the largest integer with ((n - j)/n)^n >= q (its lower end is x_(n), since the atom at the max is
above alpha/2). It covers theta iff x_(n) - x_(n - j) >= theta - x_(n): the sum of j uniform spacings exceeds the last
spacing. Spacings are exchangeable and, scaled, independent exponentials, so this is P(Gamma(j) >= Exp(1)) =
1 - E[e^(-Gamma(j))] = 1 - 2^(-j), whatever n is. As n grows j -> floor(-log(alpha/2)) (3 at alpha = 0.05), so
the "95%" interval covers 87.5% of the time, forever.

Time O(1) for the formulas, O(n log n) for the moments; space O(n).
"""
import math


def atom_at_max(n, c):
    if c >= n:
        return 1.0
    return -math.expm1(n * math.log1p(-c / n))


def bootstrap_max_moments(xs):
    n = len(xs)
    s = sorted(xs)
    top = s[-1]
    vals, cum = [], []                       # distinct values and their cumulative counts
    for i, v in enumerate(s):
        if vals and v == vals[-1]:
            cum[-1] = i + 1
        else:
            vals.append(v)
            cum.append(i + 1)
    probs, prev = [], 0.0
    for c in cum:
        f = 1.0 if c == n else math.exp(n * math.log1p(-(n - c) / n))
        probs.append(f - prev)
        prev = f
    gaps = [top - v for v in vals]
    mean_gap = math.fsum(p * g for p, g in zip(probs, gaps))
    var = math.fsum(p * (g - mean_gap) ** 2 for p, g in zip(probs, gaps))
    return [-mean_gap, math.sqrt(max(var, 0.0))]


def m_out_of_n_size(n, target):
    if 1 / n > target:
        return None
    return int(math.floor(math.log1p(-target) / math.log1p(-1 / n)))


def basic_interval_coverage(n, alpha):
    q = alpha / 2
    lq = math.log(q)
    j = 0
    while j + 1 <= n - 1 and n * math.log1p(-(j + 1) / n) >= lq:
        j += 1
    return 1 - 2.0 ** (-j)
