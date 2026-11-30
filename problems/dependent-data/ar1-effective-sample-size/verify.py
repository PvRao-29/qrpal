"""Independent oracle for the AR(1) effective sample size. No closed form is used.

- n <= 150: the brute-force double sum over the n x n autocorrelation matrix, sum_{s,t} phi^|s-t|, in exact
  fractions (the float phi is an exact binary fraction), and E[sum (x_t - xbar)^2] = n g0 - n Var(xbar) exactly.
- larger n: the variance of the running sum S_t = x_1 + ... + x_t obeys the linear recursion
      Var(S_{t+1}) = Var(S_t) + 2 phi Cov(S_t, x_t) + g0,   Cov(S_{t+1}, x_{t+1}) = phi Cov(S_t, x_t) + g0,
  a 3 x 3 matrix applied n - 1 times. The oracle raises it to the power n - 1 by repeated squaring in 70-digit
  decimals, so n up to 10^12 costs 40 squarings and the near-unit-root cancellation costs nothing.
- the large-n ratio: the same recursion at n = 10^40.
check(): n_eff = n for white noise; Var(xbar) = g0 / n_eff; n_eff / n approaches the limit."""
import math
from decimal import Decimal, localcontext
from fractions import Fraction


def _exact(phi, n):
    """(S, g0-free sum of autocorrelations over all pairs) in fractions: returns sum_{s,t} phi^|s-t|."""
    f = Fraction(phi)
    pw = [Fraction(1)]
    for _ in range(n):
        pw.append(pw[-1] * f)
    total = Fraction(0)
    for s in range(n):
        for t in range(n):
            total += pw[abs(s - t)]
    return total


def _matpow_sum(phi, n):
    """sum_{s,t} phi^|s-t| = Var(S_n) / g0 by the running-sum recursion, in decimals."""
    with localcontext() as c:
        c.prec = 70
        p = Decimal(phi)
        one, zero = Decimal(1), Decimal(0)
        M = [[one, 2 * p, one], [zero, p, one], [zero, zero, one]]
        R = [[one, zero, zero], [zero, one, zero], [zero, zero, one]]

        def mul(A, B):
            return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]

        e = n - 1
        while e:
            if e & 1:
                R = mul(R, M)
            M = mul(M, M)
            e >>= 1
        v = [one, one, one]                    # Var(S_1)/g0 = 1, Cov(S_1, x_1)/g0 = 1, constant 1
        return sum(R[0][j] * v[j] for j in range(3))


def _total(phi, n):
    """sum_{s,t} phi^|s-t| as an exact Fraction or a 70-digit Decimal."""
    return _exact(phi, n) if n <= 150 else _matpow_sum(phi, n)


def mean_variance_ar1(phi, sigma, n):
    s = _total(phi, n)
    if isinstance(s, Fraction):
        f, sg = Fraction(phi), Fraction(sigma)
        return float(sg * sg / (1 - f * f) * s / (n * n))
    with localcontext() as c:
        c.prec = 70
        p, sg = Decimal(phi), Decimal(sigma)
        return float(sg * sg / (1 - p * p) * s / (Decimal(n) * n))


def effective_sample_size(phi, n):
    s = _total(phi, n)
    if isinstance(s, Fraction):
        return float(Fraction(n * n) / s)
    with localcontext() as c:
        c.prec = 70
        return float(Decimal(n) * n / s)


def ess_ratio_limit(phi):
    n = 10 ** 40
    s = _matpow_sum(phi, n)
    with localcontext() as c:
        c.prec = 70
        return float(Decimal(n) / s)


def naive_se_ratio(phi, n):
    if n < 2:
        return None
    s = _total(phi, n)
    # Var(xbar) = g0 s / n^2 and E[s^2] = (n g0 - n Var(xbar)) / (n - 1) = g0 (n - s/n) / (n - 1).
    if isinstance(s, Fraction):
        var_mean = s / (n * n)
        naive = (n - s / n) / (n - 1) / n
        return math.sqrt(float(var_mean / naive))
    with localcontext() as c:
        c.prec = 70
        N = Decimal(n)
        var_mean = s / (N * N)
        naive = (N - s / N) / (N - 1) / N
        return float((var_mean / naive).sqrt())


def check(ref):
    fails = []
    for n in (1, 2, 7, 1000, 10 ** 9):
        if not math.isclose(ref["effective_sample_size"](0.0, n), n, rel_tol=1e-12):
            fails.append(f"white noise should have n_eff = n (n = {n})")
    for phi in (-0.9, -0.3, 0.2, 0.7, 0.99):
        for n in (1, 3, 40, 5000, 10 ** 8):
            g0 = 2.0 ** 2 / (1 - phi * phi)
            v, e = ref["mean_variance_ar1"](phi, 2.0, n), ref["effective_sample_size"](phi, n)
            if not math.isclose(v, g0 / e, rel_tol=1e-10):
                fails.append(f"Var(xbar) != g0 / n_eff at phi = {phi}, n = {n}")
        big = 10 ** 12
        if not math.isclose(ref["effective_sample_size"](phi, big) / big, ref["ess_ratio_limit"](phi), rel_tol=1e-6):
            fails.append(f"n_eff / n does not approach the limit at phi = {phi}")
    return fails
