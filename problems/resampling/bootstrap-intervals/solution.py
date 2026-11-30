"""Percentile, basic and BCa bootstrap intervals from given resamples.

theta_hat = T(x); theta*_b = T(x[resample b]); Q(q) = the q-quantile of the B values (linear interpolation at
position (B - 1) q of the sorted list, 0-based).

- Percentile: [Q(alpha/2), Q(1 - alpha/2)]: read the interval off the bootstrap distribution.
- Basic (reverse percentile): the bootstrap distribution of theta* - theta_hat stands in for that of
  theta_hat - theta. Then P(Q(alpha/2) - theta_hat <= theta_hat - theta <= Q(1 - alpha/2) - theta_hat) ~ 1 - alpha,
  i.e. theta in [2 theta_hat - Q(1 - alpha/2), 2 theta_hat - Q(alpha/2)]. It is the percentile interval reflected
  about theta_hat.
- BCa: suppose some monotone transform phi(theta) is normal with a bias z0 and a standard deviation that grows
  linearly, 1 + a phi. Then the right percentiles to read are Q(alpha_j) with
      alpha_j = Phi(z0 + (z0 + z_j) / (1 - a (z0 + z_j))),   z_j = Phi^-1(alpha/2), Phi^-1(1 - alpha/2),
  z0 = Phi^-1(#{theta* < theta_hat} / B) (median bias of the bootstrap distribution) and the acceleration from the
  jackknife values theta_(i): a = sum d_i^3 / (6 (sum d_i^2)^(3/2)), d_i = mean(theta_(.)) - theta_(i).
  With z0 = a = 0 it is the percentile interval. Undefined (None) when no or every theta* is below theta_hat
  (z0 infinite) or when 1 - a (z0 + z_j) <= 0.

Phi^-1 by Newton's method on erfc from a bisection bracket. Time O(B n + B log B + n^2), space O(B + n).
"""
import math


def _stat(v, stat):
    n = len(v)
    m = math.fsum(v) / n
    if stat == "mean":
        return m
    if stat == "sd":
        return math.sqrt(math.fsum((x - m) ** 2 for x in v) / (n - 1))
    raise ValueError(stat)


def _quantile(sorted_vals, q):
    h = (len(sorted_vals) - 1) * q
    lo = int(math.floor(h))
    if lo >= len(sorted_vals) - 1:
        return sorted_vals[-1]
    return sorted_vals[lo] + (h - lo) * (sorted_vals[lo + 1] - sorted_vals[lo])


def _phi(z):
    return 0.5 * math.erfc(-z / math.sqrt(2))


def _phi_inv(p):
    lo, hi = -40.0, 40.0
    x = 0.0
    for _ in range(200):
        f = _phi(x) - p
        if f > 0:
            hi = x
        else:
            lo = x
        d = math.exp(-x * x / 2) / math.sqrt(2 * math.pi)
        nx = x - f / d if d > 0 else (lo + hi) / 2
        if not (lo < nx < hi):
            nx = (lo + hi) / 2
        if nx == x:
            break
        x = nx
    return x


def _boot(xs, resamples, stat):
    return sorted(_stat([xs[i] for i in r], stat) for r in resamples)


def percentile_interval(xs, resamples, stat, level):
    b = _boot(xs, resamples, stat)
    a = 1 - level
    return [_quantile(b, a / 2), _quantile(b, 1 - a / 2)]


def basic_interval(xs, resamples, stat, level):
    lo, hi = percentile_interval(xs, resamples, stat, level)
    t = _stat(xs, stat)
    return [2 * t - hi, 2 * t - lo]


def bca_interval(xs, resamples, stat, level):
    b = _boot(xs, resamples, stat)
    t = _stat(xs, stat)
    below = sum(1 for v in b if v < t)
    if below == 0 or below == len(b):
        return None
    z0 = _phi_inv(below / len(b))
    n = len(xs)
    jack = [_stat(xs[:i] + xs[i + 1:], stat) for i in range(n)]
    jbar = math.fsum(jack) / n
    d = [jbar - j for j in jack]
    den = math.fsum(x * x for x in d)
    acc = math.fsum(x ** 3 for x in d) / (6 * den ** 1.5) if den > 0 else 0.0
    out = []
    for q in ((1 - level) / 2, (1 + level) / 2):
        z = _phi_inv(q)
        w = 1 - acc * (z0 + z)
        if w <= 0:
            return None
        out.append(_quantile(b, _phi(z0 + (z0 + z) / w)))
    return out
