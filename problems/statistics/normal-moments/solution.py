"""Moments of a normal, E|X - Y| and E[max(X, Y)] for a bivariate normal.

Moments. Stein's lemma, E[(X - mu) g(X)] = sigma^2 E[g'(X)], with g(x) = x^(n-1) gives

    E[X^n] = mu E[X^(n-1)] + (n - 1) sigma^2 E[X^(n-2)],     E[X^0] = 1, E[X^1] = mu.

Absolute difference. D = X - Y is normal with mean d = m1 - m2 and variance t^2 = s1^2 + s2^2 - 2 rho s1 s2.
For D ~ N(d, t^2) (a "folded normal"):

    E|D| = 2 t phi(d / t) + d (2 Phi(d / t) - 1) = t sqrt(2 / pi) exp(-d^2 / (2 t^2)) + d erf(d / (t sqrt 2)).

If t = 0 then D is the constant d and E|D| = |d|.

Maximum. max(x, y) = (x + y + |x - y|) / 2, so E[max] = (m1 + m2 + E|X - Y|) / 2.

Time O(n) for the moment, O(1) for the rest.
"""
import math


def normal_moment(mu, sigma, n):
    prev, cur = 1.0, mu                 # E[X^0], E[X^1]
    if n == 0:
        return prev
    for j in range(2, n + 1):
        prev, cur = cur, mu * cur + (j - 1) * sigma * sigma * prev
    return cur


def expected_abs_diff(m1, s1, m2, s2, rho):
    d = m1 - m2
    var = s1 * s1 + s2 * s2 - 2.0 * rho * s1 * s2
    if var <= 0:
        return abs(float(d))
    t = math.sqrt(var)
    return t * math.sqrt(2.0 / math.pi) * math.exp(-d * d / (2.0 * var)) + d * math.erf(d / (t * math.sqrt(2.0)))


def expected_max(m1, s1, m2, s2, rho):
    return 0.5 * (m1 + m2 + expected_abs_diff(m1, s1, m2, s2, rho))
