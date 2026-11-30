"""Independent oracle for the bootstrap of the maximum.

- atom_at_max and m_out_of_n_size: 60-digit decimal arithmetic, powers of (1 - c/n) by Decimal's integer power
  (repeated squaring), no logarithms; the m-out-of-n size by doubling and bisection on the defining inequality
  (1 - 1/n)^m >= 1 - target, decided in decimal.
- bootstrap_max_moments: the bootstrap law of max* from 50-digit decimal powers (k/n)^n of the empirical
  distribution function, differenced; moments in decimal on the exact data values.
- basic_interval_coverage: j is found from exact rational comparisons ((n - j)^n >= q n^n in integers, q the
  exact binary value of alpha/2; decimal for n > 400), and the coverage P(2 U_(n) - U_(n-j) >= 1) is computed by
  integrating the joint density of the two order statistics, n!/((n-j-1)!(j-1)!) u^(n-j-1) (v-u)^(j-1), exactly as a
  polynomial in rational arithmetic, for n <= 120. Beyond that the coverage is P(sum of j spacings >= the last
  spacing), computed from the exact Beta law of the last spacing's share (no 2^-j shortcut):
  P(S_last <= sum of j others) where S_last / (S_last + G) ~ Beta(1, j), i.e. 1 - P(Beta(1, j) > 1/2) = 1 - 2^-j
  appears only as the numerical integral of (j (1 - t)^(j - 1)) over (1/2, 1) by Gauss-Legendre.
check() tests that the reference's coverage tends to 1 - 2^-floor(-log(alpha/2)) and that the atom tends to 1 - e^-c."""
import bisect
import math
from decimal import Decimal, localcontext, Context
from fractions import Fraction

C60 = Context(prec=60, Emin=-10 ** 9, Emax=10 ** 9)


def atom_at_max(n, c):
    with localcontext(C60):
        return float(1 - (1 - Decimal(c) / Decimal(n)) ** n)


def m_out_of_n_size(n, target):
    with localcontext(C60):
        base = 1 - 1 / Decimal(n)
        floor = 1 - Decimal(Fraction(target).numerator) / Decimal(Fraction(target).denominator)
        ok = lambda m: base ** m >= floor
        if not ok(1):
            return None
        hi = 2
        while ok(hi):
            hi *= 2
        lo = hi // 2                       # ok(lo), not ok(hi)
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if ok(mid):
                lo = mid
            else:
                hi = mid
        return lo


def bootstrap_max_moments(xs):
    n = len(xs)
    with localcontext(Context(prec=50, Emin=-10 ** 9, Emax=10 ** 9)):
        X = sorted(Fraction(x) for x in xs)
        vals = sorted(set(X))
        probs, prev = [], Decimal(0)
        for v in vals:
            k = bisect.bisect_right(X, v)                  # #{x <= v}, exactly
            f = (Decimal(k) / n) ** n
            probs.append(f - prev)
            prev = f
        dv = [Decimal(v.numerator) / Decimal(v.denominator) for v in vals]
        mean = sum(p * v for p, v in zip(probs, dv))
        var = sum(p * (v - mean) ** 2 for p, v in zip(probs, dv))
        return [float(mean - dv[-1]), float(var.sqrt())]


def _j(n, alpha):
    q = Fraction(alpha) / 2
    j = 0
    while j + 1 <= n - 1:
        k = n - (j + 1)
        if n <= 400:
            good = Fraction(k) ** n >= q * Fraction(n) ** n
        else:
            with localcontext(C60):
                good = (Decimal(k) / n) ** n >= Decimal(q.numerator) / Decimal(q.denominator)
        if not good:
            break
        j += 1
    return j


def _poly_mul(a, b):
    out = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for k, y in enumerate(b):
                out[i + k] += x * y
    return out


def _coverage_exact(n, j):
    """P(2 V - U >= 1) for U = U_(n-j), V = U_(n) of n uniforms: integrate u from 0 to 2v - 1, then v from 1/2 to 1."""
    a, b = n - j - 1, j - 1
    const = Fraction(math.factorial(n), math.factorial(a) * math.factorial(b))
    # inner integral: sum_i C(b, i) (-1)^i v^(b - i) (2v - 1)^(a + i + 1) / (a + i + 1), as a polynomial in v
    total = [Fraction(0)]
    two_v_minus_1 = [Fraction(-1), Fraction(2)]
    for i in range(b + 1):
        p = [Fraction(1)]
        for _ in range(a + i + 1):
            p = _poly_mul(p, two_v_minus_1)
        p = _poly_mul([Fraction(0)] * (b - i) + [Fraction(1)], p)
        coef = Fraction(math.comb(b, i) * (-1) ** i, a + i + 1)
        if len(p) > len(total):
            total += [Fraction(0)] * (len(p) - len(total))
        for k, c in enumerate(p):
            total[k] += coef * c
    # outer integral over v in [1/2, 1]
    val = sum(c * (1 - Fraction(1, 2) ** (k + 1)) / (k + 1) for k, c in enumerate(total))
    return const * val


def _coverage_beta(j):
    """P(Beta(1, j) <= 1/2) by Gauss-Legendre on the density j (1 - t)^(j - 1) over [0, 1/2], 20 panels."""
    xs = [-0.9739065285171717, -0.8650633666889845, -0.6794095682990244, -0.4333953941292472, -0.1488743389816312,
          0.1488743389816312, 0.4333953941292472, 0.6794095682990244, 0.8650633666889845, 0.9739065285171717]
    ws = [0.0666713443086881, 0.1494513491505806, 0.2190863625159820, 0.2692667193099963, 0.2955242247147529,
          0.2955242247147529, 0.2692667193099963, 0.2190863625159820, 0.1494513491505806, 0.0666713443086881]
    tot, panels = 0.0, 20
    h = 0.5 / panels
    for p in range(panels):
        c = (p + 0.5) * h
        tot += sum(w * j * (1 - (c + 0.5 * h * x)) ** (j - 1) for x, w in zip(xs, ws))
    return tot * h / 2


def basic_interval_coverage(n, alpha):
    j = _j(n, alpha)
    if j == 0:
        return 0.0
    if n <= 120:
        return float(_coverage_exact(n, j))
    return _coverage_beta(j)


def check(ref):
    fails = []
    for alpha in (0.05, 0.1, 0.01, 0.3):
        want = 1 - 2.0 ** -math.floor(-math.log(alpha / 2))
        got = ref["basic_interval_coverage"](10 ** 9, alpha)
        if not math.isclose(got, want, rel_tol=1e-12):
            fails.append(f"coverage at n = 1e9, alpha = {alpha}: {got}, limit {want}")
    for c in (1, 2, 5):
        got = ref["atom_at_max"](10 ** 15, c)
        if not math.isclose(got, -math.expm1(-c), rel_tol=1e-9):
            fails.append(f"atom at n = 1e15, c = {c}: {got}, limit {-math.expm1(-c)}")
    return fails
