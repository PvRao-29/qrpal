"""Independent oracle for Four Distributions, at 50 significant digits.

- binomial: a DP over the trials (convolve one Bernoulli at a time) in exact fractions; no binomial coefficient;
- Poisson: the recursion p_0 = e^-lam, p_k = p_{k-1} lam / k, in decimal;
- geometric: P(first success at k) = P(no success in k - 1 trials) - P(no success in k), exact;
- exponential: decimal's own exp;
- conditional survival: the literal ratio P(X > s + t) / P(X > s), not simplified, in a decimal context whose
  exponent range is wide enough that neither term underflows even at s = 10^6.
The Poisson approximation error is the exact binomial minus the 50-digit Poisson, so it is free of the cancellation
a double-precision difference can suffer.
"""
from decimal import Decimal, Context, localcontext
from fractions import Fraction

CTX = Context(prec=50, Emin=-10**9, Emax=10**9)


def _binom(n, k, p):
    p = Fraction(p)
    dist = [Fraction(1)]                       # distribution of successes after 0 trials
    for _ in range(n):
        nxt = [Fraction(0)] * (len(dist) + 1)
        for j, q in enumerate(dist):
            nxt[j] += q * (1 - p)
            nxt[j + 1] += q * p
        dist = nxt
    return dist[k] if 0 <= k <= n else Fraction(0)


def _dec(fr):
    return Decimal(fr.numerator) / Decimal(fr.denominator)


def _poisson(lam, k):
    with localcontext(CTX):
        lam = Decimal(lam)
        p = (-lam).exp()
        for i in range(1, k + 1):
            p = p * lam / i
        return p


def binomial_pmf(n, k, p):
    return float(_binom(n, k, p))


def poisson_pmf(lam, k):
    return float(_poisson(lam, k)) if k >= 0 else 0.0


def geometric_pmf(p, k):
    q = 1 - Fraction(p)
    return float(q ** (k - 1) - q ** k) if k >= 1 else 0.0


def exponential_survival(lam, t):
    with localcontext(CTX):
        return float((-Decimal(lam) * Decimal(t)).exp())


def poisson_approx_error(n, p, k):
    with localcontext(CTX):
        return float(_dec(_binom(n, k, p)) - _poisson(n * p, k))


def exp_conditional_survival(lam, s, t):
    with localcontext(CTX):
        lam, s, t = Decimal(lam), Decimal(s), Decimal(t)
        return float((-lam * (s + t)).exp() / (-lam * s).exp())


def check(ref):
    """The pmfs sum to one, and the Poisson is the limit of binomials with p = lam / n."""
    fails = []
    for n, p in [(10, 0.3), (37, 0.81), (100, 0.02)]:
        tot = sum(ref["binomial_pmf"](n, k, p) for k in range(n + 1))
        if abs(tot - 1) > 1e-12:
            fails.append(f"binomial pmf for n = {n}, p = {p} sums to {tot}")
    for lam in (0.5, 7.0, 30.0):
        tot = sum(ref["poisson_pmf"](lam, k) for k in range(121))
        if abs(tot - 1) > 1e-12:
            fails.append(f"Poisson pmf for lam = {lam} sums to {tot}")
    if abs(ref["binomial_pmf"](100000, 3, 2 / 100000) - ref["poisson_pmf"](2, 3)) > 1e-5:
        fails.append("binomial(n, lam / n) does not approach the Poisson")
    return fails
