"""Independent oracle for the Edgeworth and Cornish-Fisher problem.

Edgeworth: no Hermite polynomial or coefficient is typed in. The oracle expands exp(sum_r kappa_r (it)^r / r!
e^(r-2)) as a power series in e = 1/sqrt(n) with polynomial coefficients in (it), in exact rational arithmetic
(generic series exponential), keeping kappa_3 = skew and kappa_4 = excess kurtosis. Each (it)^r maps to
He_r(x) phi(x) in the density and to -He_(r-1)(x) phi(x) in the distribution function, with He from its
three-term recursion, evaluated at x. Phi and phi come from an 80-digit decimal erf series, not math.erf.

Cornish-Fisher: formal inversion of the oracle's own expansion F(x) = Phi(x) - phi(x)[e A(x) + e^2 B(x)] by
matching powers of e in F(z + e a1 + e^2 a2) = Phi(z), done symbolically on polynomials in x (A and B as
coefficient lists, A' by differentiating the list): a1 = A, a2 = B + A A' - x A^2 / 2. z = Phi^-1(p) by bisection
on the decimal erf.

Exact gamma: P(S_n <= x) as a ratio of two numerical integrals of the unnormalised Gamma(n shape) density,
int_0^y over int_0^inf, by composite Gauss-Legendre in the variable s = t^a for a < 3 (which removes the
singularity at 0) and in t itself otherwise, over a window of +-60 standard deviations. No lgamma, no series.

check() tests the orders of the reference's errors against its own exact gamma answer: quadrupling n divides
the two-term Edgeworth error by about 8 (it is O(n^(-3/2))) and the one-term error by about 4 at a point where
the 1/n term is not zero."""
import math
from decimal import Decimal, localcontext, Context
from fractions import Fraction

PI = Decimal("3.14159265358979323846264338327950288419716939937510582097494459230781640628620899862803")


def _erf(x):
    with localcontext(Context(prec=90)):
        x = Decimal(x)
        if abs(x) > 9:
            return Decimal(1) if x > 0 else Decimal(-1)
        term, k, tot = x, 0, x
        while True:
            k += 1
            term = -term * x * x / k
            add = term / (2 * k + 1)
            tot += add
            if abs(add) < Decimal(10) ** -85:
                break
        return 2 / PI.sqrt() * tot


def _Phi(x):
    with localcontext(Context(prec=90)):
        return (1 + _erf(Decimal(x) / Decimal(2).sqrt())) / 2


def _phi(x):
    with localcontext(Context(prec=90)):
        x = Decimal(x)
        return (-(x * x) / 2).exp() / (2 * PI).sqrt()


# ---- generic Edgeworth coefficients: power series in e whose coefficients are polynomials in (it)
def _series_terms(skew, kurt, order=2):
    """Coefficients c[j][r] of e^j (it)^r in exp(psi), psi = skew (it)^3 e / 6 + kurt (it)^4 e^2 / 24."""
    psi = {1: {3: Fraction(skew) / 6}, 2: {4: Fraction(kurt) / 24}}       # e-order -> {power of it: coef}

    def mul(a, b):
        out = {}
        for j1, p1 in a.items():
            for j2, p2 in b.items():
                if j1 + j2 > order:
                    continue
                d = out.setdefault(j1 + j2, {})
                for r1, c1 in p1.items():
                    for r2, c2 in p2.items():
                        d[r1 + r2] = d.get(r1 + r2, 0) + c1 * c2
        return out

    total, power = {0: {0: Fraction(1)}}, {0: {0: Fraction(1)}}
    for k in range(1, order + 1):                     # exp(psi) = sum psi^k / k!, psi = O(e)
        power = mul(power, psi)
        for j, p in power.items():
            d = total.setdefault(j, {})
            for r, c in p.items():
                d[r] = d.get(r, 0) + c / math.factorial(k)
    return total


def _hermite_poly(r):
    """He_r as a coefficient list, by He_(k+1) = x He_k - k He_(k-1)."""
    a, b = [Fraction(1)], [Fraction(0), Fraction(1)]
    if r == 0:
        return a
    for k in range(1, r):
        nb = [Fraction(0)] + b
        for i, c in enumerate(a):
            nb[i] -= k * c
        a, b = b, nb
    return b


def _padd(p, q, s=1):
    out = [Fraction(0)] * max(len(p), len(q))
    for i, c in enumerate(p):
        out[i] += c
    for i, c in enumerate(q):
        out[i] += s * c
    return out


def _pmul(p, q):
    out = [Fraction(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            out[i + j] += a * b
    return out


def _pscale(p, c):
    return [c * a for a in p]


def _peval(p, x):
    with localcontext(Context(prec=90)):
        x, acc = Decimal(x), Decimal(0)
        for c in reversed(p):                            # Horner
            acc = acc * x + Decimal(c.numerator) / Decimal(c.denominator)
        return acc


def _AB(skew, kurt):
    """F = Phi - phi (e A + e^2 B), A and B as polynomials in x."""
    terms = _series_terms(skew, kurt)
    polys = {}
    for j in (1, 2):
        acc = [Fraction(0)]
        for r, c in terms.get(j, {}).items():
            acc = _padd(acc, _pscale(_hermite_poly(r - 1), c))
        polys[j] = acc
    return polys[1], polys[2]


def edgeworth_cdf(x, n, skew, exkurt, terms):
    A, B = _AB(skew, exkurt)
    with localcontext(Context(prec=90)):
        e = 1 / Decimal(n).sqrt()
        out = _Phi(x)
        corr = Decimal(0)
        if terms >= 1:
            corr += e * _peval(A, x)
        if terms >= 2:
            corr += e * e * _peval(B, x)
        return float(out - _phi(x) * corr)


def _Phi_inv(p):
    with localcontext(Context(prec=60)):
        target = Decimal(Fraction(p).numerator) / Decimal(Fraction(p).denominator)
        lo, hi = Decimal(-15), Decimal(15)
        while hi - lo > Decimal(10) ** -25:
            mid = (lo + hi) / 2
            if _Phi(mid) < target:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2


def cornish_fisher_quantile(p, n, skew, exkurt, terms):
    A, B = _AB(skew, exkurt)
    dA = [i * c for i, c in enumerate(A)][1:] or [Fraction(0)]
    a2 = _padd(_padd(B, _pmul(A, dA)), _pscale(_pmul([Fraction(0), Fraction(1)], _pmul(A, A)), Fraction(1, 2)), -1)
    z = _Phi_inv(p)
    with localcontext(Context(prec=60)):
        e = 1 / Decimal(n).sqrt()
        q = z
        if terms >= 1:
            q += e * _peval(A, z)
        if terms >= 2:
            q += e * e * _peval(a2, z)
        return float(q)


# ---- exact gamma by quadrature
def _gl(m):
    xs, ws = [], []
    for i in range(1, m + 1):
        x = math.cos(math.pi * (i - 0.25) / (m + 0.5))
        for _ in range(100):
            p0, p1 = 1.0, x
            for k in range(2, m + 1):
                p0, p1 = p1, ((2 * k - 1) * x * p1 - (k - 1) * p0) / k
            dp = m * (x * p1 - p0) / (x * x - 1)
            dx = p1 / dp
            x -= dx
            if abs(dx) < 1e-16:
                break
        xs.append(x)
        ws.append(2 / ((1 - x * x) * dp * dp))
    return xs, ws


GX, GW = _gl(20)


def _quad(f, a, b, panels=400):
    if b <= a:
        return 0.0
    h = (b - a) / panels
    tot = 0.0
    for p in range(panels):
        c = a + (p + 0.5) * h
        tot += math.fsum(w * f(c + 0.5 * h * x) for x, w in zip(GX, GW))
    return tot * h / 2


def gamma_mean_cdf(x, n, shape):
    a = n * shape
    y = a + x * math.sqrt(a)
    if y <= 0:
        return 0.0
    mode = max(a - 1, 0.0)
    c = (a - 1) * math.log(mode) - mode if mode > 0 else 0.0          # log of the peak, to keep exp in range
    sd = math.sqrt(a)
    top = a + 60 * sd + 60
    if a < 3:
        # t = s^(1/a): t^(a-1) e^(-t) dt = (1/a) e^(-s^(1/a)) ds
        f = lambda s: math.exp(-(s ** (1 / a))) if s > 0 else 1.0
        inside = _quad(f, 0.0, y ** a)
        outside = _quad(f, y ** a, top ** a, 2000)
    else:
        lo = max(0.0, a - 60 * sd)
        f = lambda t: math.exp((a - 1) * math.log(t) - t - c) if t > 0 else 0.0
        inside = _quad(f, lo, y)
        outside = _quad(f, y, top)
    return inside / (inside + outside)


def check(ref):
    fails = []
    for x in (-1.2, 0.7, 1.8):
        err = {}
        for n in (40, 160):
            exact = ref["gamma_mean_cdf"](x, n, 1.0)
            err[n] = [abs(ref["edgeworth_cdf"](x, n, 2.0, 6.0, k) - exact) for k in (1, 2)]
        r1, r2 = err[40][0] / err[160][0], err[40][1] / err[160][1]
        if not 3 < r1 < 5.5:
            fails.append(f"one-term Edgeworth error should fall by about 4 when n quadruples (x={x}): ratio {r1}")
        if not 5.5 < r2 < 11:
            fails.append(f"two-term Edgeworth error should fall by about 8 when n quadruples (x={x}): ratio {r2}")
    for p in (0.01, 0.3, 0.9):
        q = ref["cornish_fisher_quantile"](p, 200, 2.0, 6.0, 2)
        if abs(ref["edgeworth_cdf"](q, 200, 2.0, 6.0, 2) - p) > 2e-4:
            fails.append(f"Edgeworth CDF at the Cornish-Fisher quantile is not close to p = {p}")
    return fails
