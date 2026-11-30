"""Independent oracle for brent.

- iqi_step: solve the 3x3 Vandermonde system for the quadratic x = u + v y + w y^2 through the three points, in
  exact fractions, and return u (its value at y = 0);
- brent_root: plain bisection to 1e-40 in 60-digit decimals with the polynomial evaluated exactly as a power sum;
  end values and the no-sign-change case decided in exact fractions;
- irr: bisection directly on the rate, NPV(r) = sum cf_t / (1 + r)^t in 60-digit decimals, over (-1, 1e4).
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as Fr


def iqi_step(a, fa, b, fb, c, fc):
    if fa == fb or fa == fc or fb == fc:
        return None
    ys = [Fr(fa), Fr(fb), Fr(fc)]
    xs = [Fr(a), Fr(b), Fr(c)]
    M = [[Fr(1), y, y * y, x] for y, x in zip(ys, xs)]
    for i in range(3):
        p = next(r for r in range(i, 3) if M[r][i] != 0)
        M[i], M[p] = M[p], M[i]
        for r in range(3):
            if r != i and M[r][i] != 0:
                f = M[r][i] / M[i][i]
                M[r] = [u - f * v for u, v in zip(M[r], M[i])]
    return float(M[0][3] / M[0][0])


def _pd(coeffs, x):
    n = len(coeffs) - 1
    return sum(D(c) * x ** (n - i) if n - i else D(c) for i, c in enumerate(coeffs))


def brent_root(coeffs, lo, hi, tol):
    fq = lambda x: sum(Fr(c) * Fr(x) ** (len(coeffs) - 1 - i) for i, c in enumerate(coeffs))
    flo, fhi = fq(lo), fq(hi)
    if flo == 0:
        return lo
    if fhi == 0:
        return hi
    if (flo > 0) == (fhi > 0):
        return None
    with localcontext() as c:
        c.prec = 60
        a, b, sa = D(lo), D(hi), flo > 0
        while b - a > D("1e-40"):
            m = (a + b) / 2
            fm = _pd(coeffs, m)
            if fm == 0:
                return float(m)
            if (fm > 0) == sa:
                a = m
            else:
                b = m
        return float((a + b) / 2)


def irr(cashflows):
    if all(c >= 0 for c in cashflows) or all(c <= 0 for c in cashflows):
        return None
    with localcontext() as c:
        c.prec = 60
        npv = lambda r: sum(D(cf) / (1 + r) ** t for t, cf in enumerate(cashflows))
        a, b = D(-1) + D("1e-12"), D(10000)
        sa = npv(a) > 0
        for _ in range(200):
            m = (a + b) / 2
            if (npv(m) > 0) == sa:
                a = m
            else:
                b = m
        return float((a + b) / 2)
