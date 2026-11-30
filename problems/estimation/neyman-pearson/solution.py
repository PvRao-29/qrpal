"""Neyman-Pearson: the most powerful test rejects where the likelihood ratio p1 / p0 is largest.

Choosing a (randomised) test is choosing phi(x) in [0, 1], the probability of rejecting at x, to maximise the power
sum phi p1 subject to the size sum phi p0 <= alpha. That is a fractional knapsack: each outcome costs p0(x) of size
and earns p1(x) of power, so take outcomes in decreasing order of p1 / p0 (outcomes with p0 = 0 are free) until
the size budget is spent, and take a fraction of the last one. Ties do not matter: tied outcomes earn power at
the same rate. Outcomes with p1 = 0 are never worth taking.

Binomial(n, p) with p1 > p0: the ratio (p1/p0)^x ((1-p1)/(1-p0))^(n-x) increases in x, so the test rejects for
large x: reject if X > c, with probability gamma if X = c, where c is the smallest integer with P0(X > c) <= alpha
and gamma = (alpha - P0(X > c)) / P0(X = c) makes the size exactly alpha. It does not depend on p1 (uniformly
most powerful); the power does.

Numerics: ratios are compared through logarithms (p0 can be 1e-300); binomial pmfs are computed as logs and the
tails are summed from the far end with a running log-sum-exp, so a size of 1e-50 is handled.

Time O(m log m) for m outcomes; O(n) for the binomial.
"""
import math


def np_power(p0, p1, alpha):
    free = math.fsum(b for a, b in zip(p0, p1) if a == 0 and b > 0)
    items = sorted(((math.log(b) - math.log(a), a, b) for a, b in zip(p0, p1) if a > 0 and b > 0), reverse=True)
    budget, power = alpha, free
    for _, a, b in items:
        if a <= budget:
            budget -= a
            power += b
        else:
            power += b * (budget / a)
            break
    return min(power, 1.0)


def _log_pmf(n, p):
    lp, lq = math.log(p), math.log1p(-p)
    base = math.lgamma(n + 1)
    return [base - math.lgamma(k + 1) - math.lgamma(n - k + 1) + k * lp + (n - k) * lq for k in range(n + 1)]


def _logaddexp(x, y):
    if x == -math.inf:
        return y
    hi, lo = max(x, y), min(x, y)
    return hi + math.log1p(math.exp(lo - hi))


def binomial_mp_test(n, p0, p1, alpha):
    l0, l1 = _log_pmf(n, p0), _log_pmf(n, p1)
    log_alpha = math.log(alpha)
    # upper tails P(X > c) for c = n, n-1, ..., as logs
    tail0 = tail1 = -math.inf
    c = n
    while c > 0:
        nxt = _logaddexp(tail0, l0[c])          # P0(X > c - 1)
        if nxt > log_alpha:
            break
        tail0, tail1 = nxt, _logaddexp(tail1, l1[c])
        c -= 1
    gamma = (alpha - math.exp(tail0)) / math.exp(l0[c])
    gamma = min(max(gamma, 0.0), 1.0)
    power = math.exp(tail1) + gamma * math.exp(l1[c])
    return [c, gamma, power]
