"""Rao-Blackwellising an unbiased estimator of a Poisson probability.

X_1..X_n ~ Poisson(lambda), T = sum X_i is sufficient (and complete). The crude estimator 1{X_1 = 0} is unbiased for
e^-lambda. Rao-Blackwell: h(T) = E[1{X_1 = 0} | T] is unbiased with no larger variance, and by completeness it is
the UMVUE. Given T, X_1 ~ Binomial(T, 1/n) (each of the T events falls in observation 1 with probability 1/n), so
    h(T) = (1 - 1/n)^T,    and for P(X = k):  h_k(T) = C(T, k) (1/n)^k (1 - 1/n)^(T - k).

Variances. Var(1{X_1 = 0}) = e^-lambda (1 - e^-lambda). With T ~ Poisson(n lambda) and s = (1 - 1/n)^2,
E[s^T] = exp(n lambda (s - 1)) = exp(-2 lambda + lambda / n), so Var(h) = e^(-2 lambda) (e^(lambda/n) - 1).
Cramer-Rao for g(lambda) = e^-lambda: g'^2 / (n I) with I = 1 / lambda, i.e. lambda e^(-2 lambda) / n. The UMVUE
is above the bound for every finite n (e^x - 1 > x), and the ratio tends to 1.

Numerics: expm1 for e^(lambda/n) - 1 and 1 - e^-lambda (tiny lambda or huge n); powers as exp(T log1p(-1/n)); the
binomial coefficient as a sum of min(k, T - k) logarithms, which stays accurate where differences of lgamma
values near 10^7 do not.

Time O(n) for the sample sums, O(min(k, T - k)) for the coefficient.
"""
import math


def _log_pmf(T, k, n):
    """log of C(T, k) (1/n)^k (1 - 1/n)^(T - k) for n >= 2, 0 <= k <= T."""
    j = min(k, T - k)
    logc = math.fsum(math.log((T - j + i) / i) for i in range(1, j + 1))
    return logc - k * math.log(n) + (T - k) * math.log1p(-1.0 / n)


def rb_zero(xs):
    if not xs:
        return None
    n, T = len(xs), sum(xs)
    if n == 1:
        return 1.0 if T == 0 else 0.0
    return math.exp(T * math.log1p(-1.0 / n))


def rb_pk(xs, k):
    if not xs:
        return None
    n, T = len(xs), sum(xs)
    if k > T:
        return 0.0
    if n == 1:
        return 1.0 if T == k else 0.0
    return math.exp(_log_pmf(T, k, n))


def zero_estimator_variances(lam, n):
    e = math.exp(-lam)
    naive = e * -math.expm1(-lam)
    rb = math.exp(-2 * lam) * math.expm1(lam / n)
    crb = lam * math.exp(-2 * lam) / n
    return [naive, rb, crb]
