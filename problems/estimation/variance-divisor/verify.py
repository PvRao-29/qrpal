"""Independent oracle for the divisor problem: exact enumeration.

The bias, variance and MSE of SS / d depend on the distribution only through sigma2 and the kurtosis (the formula
under test claims this). So the oracle draws the sample from a three-point distribution with exactly that
variance and kurtosis, -a, 0, a with probabilities q/2, 1 - q, q/2 where q = 1 / kurtosis and a^2 = sigma2 kurtosis,
and computes E[SS / d] and E[(SS / d)^2] exactly (fractions.Fraction) by summing over every count vector
(i, j, l) of the three values with its multinomial probability. SS only depends on the counts:
SS = a^2 (i + l) - a^2 (l - i)^2 / n. The normal case uses kurtosis 3. best_divisor minimises the exact MSE,
E[SS^2] / d^2 - 2 sigma2 E[SS] / d + sigma2^2, at d = E[SS^2] / (sigma2 E[SS]).

Enumeration is O(n^2) terms, so tests with n above 120 are skipped (covers)."""
import math
from fractions import Fraction


def covers(test):
    return test["args"][0] <= 120


def _moments(n, sigma2, kurtosis):
    """E[SS] and E[SS^2] by enumeration over the counts of -a, 0, a."""
    k = Fraction(kurtosis)
    q, a2 = 1 / k, Fraction(sigma2) * k
    pe, pz = q / 2, 1 - q
    e1 = e2 = Fraction(0)
    for i in range(n + 1):
        for l in range(n + 1 - i):
            j = n - i - l
            prob = math.comb(n, i) * math.comb(n - i, l) * pe ** (i + l) * pz ** j
            if prob == 0:
                continue
            ss = a2 * (i + l) - a2 * Fraction((l - i) ** 2, n)
            e1 += prob * ss
            e2 += prob * ss * ss
    return e1, e2


def _risk(n, d, sigma2, kurtosis):
    e1, e2 = _moments(n, sigma2, kurtosis)
    fd, s2 = Fraction(d), Fraction(sigma2)
    mean = e1 / fd
    var = e2 / fd ** 2 - mean ** 2
    return [float(mean - s2), float(var), float(e2 / fd ** 2 - 2 * s2 * mean + s2 * s2)]


def divisor_risk(n, d, sigma2):
    return _risk(n, d, sigma2, 3)


def divisor_risk_general(n, d, sigma2, kurtosis):
    return _risk(n, d, sigma2, kurtosis)


def best_divisor(n, kurtosis):
    if n < 2:
        return None
    e1, e2 = _moments(n, 1, kurtosis)
    return float(e2 / e1)


def check(ref):
    """The best divisor really minimises the reference's own MSE, and n - 1 is unbiased for every kurtosis."""
    fails = []
    for n in (2, 3, 7, 30, 1000):
        for kurt in (1.0, 1.8, 3.0, 9.0, 40.0):
            d = ref["best_divisor"](n, kurt)
            m = ref["divisor_risk_general"](n, d, 1.0, kurt)[2]
            for e in (0.999, 1.001):
                if ref["divisor_risk_general"](n, d * e, 1.0, kurt)[2] < m:
                    fails.append(f"best_divisor({n}, {kurt}) = {d} is not the minimiser")
            if abs(ref["divisor_risk_general"](n, n - 1, 1.0, kurt)[0]) > 1e-12:
                fails.append(f"SS / (n - 1) should be unbiased (n = {n}, kurtosis {kurt})")
    return fails
