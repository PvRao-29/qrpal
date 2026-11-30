"""Four distributions: binomial, Poisson, geometric, exponential.

binomial_pmf: one particular sequence with k successes has probability p^k (1 - p)^(n - k), and there are
C(n, k) such sequences.

poisson_pmf: the limit of Binomial(n, lam / n) as n grows: C(n, k) (lam / n)^k -> lam^k / k! and
(1 - lam / n)^(n - k) -> e^-lam.

geometric_pmf: k - 1 failures, then a success: (1 - p)^(k - 1) p.

exponential_survival: no event in [0, t] at rate lam. Chop time into slices of length dt, each with event
probability lam dt: (1 - lam dt)^(t / dt) -> e^(-lam t).

poisson_approx_error: binomial minus Poisson with lam = n p. It is of order p times the pmf, so it is small
when p is small, whatever n is.

exp_conditional_survival: P(X > s + t) / P(X > s) = e^(-lam (s + t)) / e^(-lam s) = e^(-lam t). The time already
waited cancels (memorylessness); returning the simplified form also avoids 0 / 0 when lam * s is huge.

Time O(k) for the factorial and powers, space O(1).
"""
import math


def binomial_pmf(n, k, p):
    if k < 0 or k > n:
        return 0.0
    return math.comb(n, k) * p ** k * (1.0 - p) ** (n - k)


def poisson_pmf(lam, k):
    if k < 0:
        return 0.0
    return math.exp(-lam) * lam ** k / math.factorial(k)


def geometric_pmf(p, k):
    if k < 1:
        return 0.0
    return (1.0 - p) ** (k - 1) * p


def exponential_survival(lam, t):
    return math.exp(-lam * t)


def poisson_approx_error(n, p, k):
    return binomial_pmf(n, k, p) - poisson_pmf(n * p, k)


def exp_conditional_survival(lam, s, t):
    return math.exp(-lam * t)
