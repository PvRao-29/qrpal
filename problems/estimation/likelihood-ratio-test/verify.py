"""Independent oracle for the likelihood ratio tests.

chi2_sf: the closed forms for integer degrees of freedom, not the incomplete gamma function. Even df = 2m:
Q = e^(-x/2) sum_{j<m} (x/2)^j / j!. Odd df = 2m + 1: Q = erfc(sqrt(x/2)) + e^(-x/2) sum_{j=1..m} (x/2)^(j - 1/2) / Gamma(j + 1/2),
with Gamma(j + 1/2) = (2j)! sqrt(pi) / (4^j j!). The sums are in 60-digit decimal arithmetic; only erfc is a float.

The statistics: the two maximised log-likelihoods are evaluated separately, in decimal, and subtracted (including the
-lambda t terms that the reference's simplified form cancels analytically); for the table, the multinomial
log-likelihoods of the saturated and the independence model. check() tests Wilks' calibration: under the null, the
reference's p-value for a 2-group Poisson comparison is close to uniform (exact enumeration of the null
distribution, P(p <= 0.05) within a point of 5%)."""
import math
from decimal import Decimal, Context, localcontext

CTX = Context(prec=60, Emin=-10 ** 6, Emax=10 ** 6)


def chi2_sf(x, df):
    if x <= 0:
        return 1.0
    with localcontext(CTX):
        y = Decimal(x) / 2
        ey = (-y).exp()
        if df % 2 == 0:
            m = df // 2
            term, s = Decimal(1), Decimal(0)
            for j in range(m):
                if j:
                    term = term * y / j
                s += term
            return float(ey * s)
        m = (df - 1) // 2
        sqrt_pi = Decimal("1.7724538509055160272981674833411451827975494561223871282138")
        s = Decimal(0)
        for j in range(1, m + 1):
            gamma = Decimal(math.factorial(2 * j)) * sqrt_pi / (Decimal(4) ** j * math.factorial(j))
            s += y ** (j - 1) * y.sqrt() / gamma
        return float(Decimal(math.erfc(math.sqrt(x / 2))) + ey * s)


def _xlogy(c, y):
    return Decimal(0) if c == 0 else Decimal(c) * y.ln()


def poisson_rate_lrt(counts, exposures):
    df = len(counts) - 1
    with localcontext(CTX):
        C, T = sum(Decimal(c) for c in counts), sum(Decimal(t) for t in exposures)
        if C == 0:
            return [0.0, df, 1.0]
        lam0 = C / T
        # log L up to the log c! terms, which are the same in both models
        l1 = sum(-Decimal(c) + _xlogy(c, Decimal(c)) for c in counts)            # lambda_i t_i = c_i
        l0 = sum(-lam0 * Decimal(t) + _xlogy(c, lam0 * Decimal(t)) for c, t in zip(counts, exposures))
        g = float(2 * (l1 - l0))
    return [g, df, chi2_sf(g, df)]


def independence_lrt(table):
    with localcontext(CTX):
        n = Decimal(sum(map(sum, table)))
        rows = [Decimal(sum(r)) for r in table]
        cols = [Decimal(sum(c)) for c in zip(*table)]
        l1 = sum(_xlogy(o, Decimal(o) / n) for r in table for o in r)
        l0 = sum(_xlogy(o, rows[i] * cols[j] / (n * n)) for i, r in enumerate(table) for j, o in enumerate(r))
        g = float(2 * (l1 - l0))
    df = (len(table) - 1) * (len(table[0]) - 1)
    return [g, df, chi2_sf(g, df)]


def check(ref):
    """Exact null distribution of the 2-group test: given the total N, group 1's count is Binomial(N, t1 / T)."""
    fails = []
    for N, t1, t2 in ((200, 1.0, 1.0), (500, 1.0, 3.0)):
        q = t1 / (t1 + t2)
        rej = 0.0
        for c1 in range(N + 1):
            p = ref["poisson_rate_lrt"]([c1, N - c1], [t1, t2])[2]
            if p <= 0.05:
                rej += math.comb(N, c1) * q ** c1 * (1 - q) ** (N - c1)
        if abs(rej - 0.05) > 0.01:
            fails.append(f"Wilks calibration is off for N={N}, t=({t1},{t2}): P(p <= 0.05) = {rej}")
    return fails
