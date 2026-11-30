"""Maximum likelihood for right-censored lifetimes, with observed-information standard errors.

Each unit has a time t_i and a flag: observed (it failed at t_i, contributing the density) or censored (it was still
alive at t_i, contributing the survival function). d = number of failures.

Exponential, rate r: log L = d log r - r sum t. The score d / r - sum t vanishes at r = d / sum t, and the observed
information is d / r^2, so se = r / sqrt(d). No failures: the likelihood increases as r -> 0, no MLE.

Weibull, shape k and scale lam: log f = log k - log lam + (k - 1) log(t / lam) - (t / lam)^k, log S = -(t / lam)^k.
In (k, eta = log lam), with u_i = log t_i - eta and w_i = e^(k u_i):
    l = d log k + (k - 1) sum_obs log t - d k eta... written as  sum_obs (log k + (k - 1) u_i - eta) - sum_all w_i,
    dl/deta = k (sum w - d),     dl/dk = d / k + sum_obs u_i - sum w_i u_i.
For fixed k the first gives lam^k = sum t^k / d (profile); substituting, the profile score in k is
    g(k) = d / k + sum_obs log t - d (sum t^k log t) / (sum t^k),
which decreases strictly in k from +inf; it has a root iff not every observed time equals the largest time of all
(otherwise the likelihood keeps rising as k -> inf). The root is found by Newton's method on g, safeguarded by
bisection. At the MLE (where sum w = d) the observed information in (k, eta) is
    J = [[d / k^2 + sum w u^2, -k sum w u], [-k sum w u, k^2 d]],
and the covariance is J^-1. Because the score is zero there, se(lam) = lam se(eta).

Numerics: t^k is never formed: every weight is exp(k (log t_i - max log t)), so times of 1e30 with shape 50 are fine.

Time O(n) per Newton step, O(n log(1/eps)) overall.
"""
import math


def exponential_censored(times, observed):
    d = sum(1 for o in observed if o)
    if d == 0:
        return None
    r = d / math.fsum(times)
    return [r, r / math.sqrt(d)]


def weibull_loglik(times, observed, shape, scale):
    k, le = shape, math.log(scale)
    out = []
    for t, o in zip(times, observed):
        u = math.log(t) - le
        if o:
            out.append(math.log(k) - le + (k - 1) * u)
        out.append(-math.exp(k * u))
    return math.fsum(out)


def _profile(logs, k):
    """(log sum t^k, weighted mean of log t, weighted variance of log t), weights t^k."""
    m = max(logs)
    w = [math.exp(k * (x - m)) for x in logs]
    s = math.fsum(w)
    mean = math.fsum(wi * x for wi, x in zip(w, logs)) / s
    var = math.fsum(wi * (x - mean) ** 2 for wi, x in zip(w, logs)) / s
    return k * m + math.log(s), mean, var


def weibull_censored(times, observed):
    logs = [math.log(t) for t in times]
    obs = [x for x, o in zip(logs, observed) if o]
    d = len(obs)
    if d == 0 or all(x == max(logs) for x in obs):
        return None
    so = math.fsum(obs)
    g = lambda k: d / k + so - d * _profile(logs, k)[1]
    # g'(k) = -d / k^2 - d * (weighted variance of log t)
    lo, hi = 1e-3, 1.0
    while g(lo) <= 0:
        lo /= 2
    while g(hi) > 0:
        hi *= 2
    k = 0.5 * (lo + hi)
    for _ in range(300):
        _, mean, var = _profile(logs, k)
        gk = d / k + so - d * mean
        if gk > 0:
            lo = k
        else:
            hi = k
        step = k + gk / (d / k ** 2 + d * var)
        new = step if lo < step < hi else 0.5 * (lo + hi)
        if abs(new - k) <= 1e-15 * k:
            k = new
            break
        k = new
    logsum, _, _ = _profile(logs, k)
    eta = (logsum - math.log(d)) / k
    u = [x - eta for x in logs]
    w = [math.exp(k * ui) for ui in u]
    swu = math.fsum(wi * ui for wi, ui in zip(w, u))
    swu2 = math.fsum(wi * ui * ui for wi, ui in zip(w, u))
    a, b, c = d / k ** 2 + swu2, -k * swu, k * k * d          # J = [[a, b], [b, c]]
    det = a * c - b * b
    var_k, var_eta = c / det, a / det
    lam = math.exp(eta)
    return [k, lam, math.sqrt(var_k), lam * math.sqrt(var_eta)]
