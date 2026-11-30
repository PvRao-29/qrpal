"""Independent oracle for the Wald coverage problem, in 50-digit decimal arithmetic.

Coverage at p: every outcome k = 0..n is tested for membership one by one with the defining inequality
|k/n - p| <= z sqrt(k (n - k)) / n^1.5 (squared, in decimal), with no use of the quadratic in k and its roots; the
binomial pmf is built by the multiplicative recursion from P(X = 0) = (1 - p)^n, in decimal (no lgamma).

Worst case: the endpoints L_k, U_k of all n + 1 intervals are computed in decimal; on each piece between consecutive
endpoints the covering set is found by brute-force membership at the piece's midpoint, and its probability is
evaluated at both ends of the piece. check() tests the reference's infimum against a dense grid of the reference's
own coverage function (every grid value must be at least the infimum, and the smallest one close to it), which
checks the claim that the minimum on each piece is at one of its ends. Large n is skipped (covers)."""
import math
from decimal import Decimal, Context, localcontext

CTX = Context(prec=50, Emin=-10 ** 7, Emax=10 ** 7)


def covers(test):
    n = test["args"][0]
    return n <= 400 if test["call"] == "worst_wald_coverage" else n <= 200000


def _pmf(n, p):
    """[P(X = k)] for k = 0..n, by P(k + 1) = P(k) (n - k) / (k + 1) * p / (1 - p)."""
    q = 1 - p
    r = p / q
    out = [q ** n]
    for k in range(n):
        out.append(out[-1] * (n - k) / (k + 1) * r)
    return out


def _covered(n, p, z2, k):
    d = Decimal(k) / n - p
    return d * d <= z2 * k * (n - k) / (Decimal(n) ** 3)


def wald_coverage(n, p, z):
    with localcontext(CTX):
        P, z2 = Decimal(p), Decimal(z) ** 2
        pm = _pmf(n, P)
        return float(sum(pm[k] for k in range(n + 1) if _covered(n, P, z2, k)))


def score_coverage(n, p, z):
    with localcontext(CTX):
        P, z2 = Decimal(p), Decimal(z) ** 2
        pm = _pmf(n, P)
        return float(sum(pm[k] for k in range(n + 1) if (Decimal(k) - n * P) ** 2 <= z2 * n * P * (1 - P)))


def worst_wald_coverage(n, z, p_lo, p_hi):
    with localcontext(CTX):
        Z, lo, hi = Decimal(z), Decimal(p_lo), Decimal(p_hi)
        z2 = Z * Z
        pts = {lo, hi}
        for k in range(n + 1):
            h = Z * (Decimal(k * (n - k))).sqrt() / Decimal(n) ** Decimal("1.5")
            for e in (Decimal(k) / n - h, Decimal(k) / n + h):
                if lo < e < hi:
                    pts.add(e)
        pts = sorted(pts)
        best = None
        for a, b in zip(pts, pts[1:]):
            m = (a + b) / 2
            ks = [k for k in range(n + 1) if _covered(n, m, z2, k)]
            for end in (a, b):
                pm = _pmf(n, end)
                v = sum(pm[k] for k in ks)
                best = v if best is None or v < best else best
        return float(best)


def check(ref):
    fails = []
    for n, z, lo, hi in ((10, 1.96, 0.1, 0.9), (37, 1.96, 0.05, 0.95), (120, 2.576, 0.3, 0.7), (60, 1.0, 0.01, 0.2)):
        inf = ref["worst_wald_coverage"](n, z, lo, hi)
        m = 20000
        grid = [ref["wald_coverage"](n, lo + (hi - lo) * i / m, z) for i in range(m + 1)]
        g = min(grid)
        if g < inf - 1e-12:
            fails.append(f"a grid point has coverage {g} below the reported infimum {inf} (n={n})")
        if g - inf > 5e-3:
            fails.append(f"the grid never comes near the reported infimum: {g} vs {inf} (n={n})")
    return fails
