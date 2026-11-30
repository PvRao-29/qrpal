"""Independent oracle for marchenko-pastur. Nothing here uses the reference's closed forms.

- Edges: the support of the Marchenko-Pastur law is read off its Stieltjes transform. The companion transform m
  satisfies z = -1/m + y sigma2 / (1 + sigma2 m), and the edges of the support are the values of z at the critical
  points of that map (Silverstein and Choi). The critical points are found by bisection on the sign of dz/dm in
  40-digit decimals, one in (-1/sigma2, 0) for the upper edge and one outside it for the lower edge.
- Fraction above t: the density sqrt((b - x)(x - a)) / (2 pi sigma2 y x) is integrated numerically from t to b
  by adaptive Gauss-Legendre quadrature after the substitution x = a + (b - a) sin^2 v, which removes the
  square-root endpoint singularities.
- Quantile: bisection on that numerical integral.

check(ref) tests moment identities on the reference: integral of P(lambda > t) dt = E[lambda] = sigma2 and
integral of 2t P(lambda > t) dt = E[lambda^2] = sigma2^2 (1 + y), the limits of tr(S)/N and tr(S^2)/N, which
hold for every y (the atom at zero included)."""
import math
from decimal import Decimal as D, localcontext


def _crit(y, s2, lo, hi):
    """Root of dz/dm = 1/m^2 - y s2^2 / (1 + s2 m)^2 in (lo, hi), by bisection on its sign."""
    def g(m):
        return 1 / (m * m) - y * s2 * s2 / ((1 + s2 * m) ** 2)
    glo = g(lo)
    for _ in range(170):
        mid = (lo + hi) / 2
        if (g(mid) > 0) == (glo > 0):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def mp_edges(ratio, sigma2):
    with localcontext() as c:
        c.prec = 40
        y, s2 = D(repr(float(ratio))), D(repr(float(sigma2)))

        def z(m):
            return -1 / m + y * s2 / (1 + s2 * m)
        eps = D("1e-30")
        # upper edge: a local minimum of z on (-1/s2, 0); dz/dm < 0 near -1/s2 and > 0 near 0
        mu = _crit(y, s2, -1 / s2 + eps, -eps)
        upper = z(mu)
        if y == 1:
            lower = D(0)                    # the other critical point has gone to infinity: z -> 0
        elif y < 1:                         # a local maximum of z on (-inf, -1/s2): bracket in m = -1/s2 - w
            lower = z(_crit(y, s2, -1 / s2 - D(10) ** 30, -1 / s2 - eps))
        else:                               # y > 1: on (0, inf)
            lower = z(_crit(y, s2, eps, D(10) ** 30))
        return [float(lower), float(upper)]


# ---- adaptive Gauss-Legendre

def _legendre(n):
    nodes = []
    for i in range(1, n + 1):
        x = math.cos(math.pi * (i - 0.25) / (n + 0.5))
        for _ in range(100):
            p0, p1 = 1.0, x
            for k in range(2, n + 1):
                p0, p1 = p1, ((2 * k - 1) * x * p1 - (k - 1) * p0) / k
            dp = n * (x * p1 - p0) / (x * x - 1)
            dx = p1 / dp
            x -= dx
            if abs(dx) < 1e-16:
                break
        nodes.append((x, 2 / ((1 - x * x) * dp * dp)))
    return nodes


GL = _legendre(12)


def _gl(f, lo, hi):
    c, r = (lo + hi) / 2, (hi - lo) / 2
    return r * sum(w * f(c + r * x) for x, w in GL)


def _adapt(f, lo, hi, whole, tol, depth=0):
    mid = (lo + hi) / 2
    left, right = _gl(f, lo, mid), _gl(f, mid, hi)
    if depth > 40 or abs(left + right - whole) <= tol:
        return left + right
    return _adapt(f, lo, mid, left, tol / 2, depth + 1) + _adapt(f, mid, hi, right, tol / 2, depth + 1)


def _integral(f, lo, hi, tol=1e-15):
    return _adapt(f, lo, hi, _gl(f, lo, hi), tol)


def _above(ratio, sigma2, t, edges):
    a, b = edges
    if t >= b:
        return 0.0
    w = b - a
    t = max(t, a)
    v0 = math.asin(math.sqrt(min(1.0, (t - a) / w)))

    def f(v):
        s, c = math.sin(v), math.cos(v)
        x = a + w * s * s
        return (w * s * c) * (2 * w * s * c) / x          # sqrt((b-x)(x-a)) dx / x
    return _integral(f, v0, math.pi / 2) / (2 * math.pi * sigma2 * ratio)


def mp_fraction_above(ratio, sigma2, threshold):
    return _above(ratio, sigma2, threshold, mp_edges(ratio, sigma2))


def mp_quantile_above(ratio, sigma2, fraction):
    edges = mp_edges(ratio, sigma2)
    mass = _above(ratio, sigma2, edges[0], edges)
    if not (0 < fraction < mass - 1e-12):
        return None
    lo, hi = edges
    for _ in range(80):
        mid = (lo + hi) / 2
        if _above(ratio, sigma2, mid, edges) > fraction:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


TOLERANCE = {"rtol": 1e-8, "atol": 1e-10}


def check(ref):
    fails = []
    for y, s2 in [(0.25, 1.0), (0.7, 2.0), (1.0, 1.0), (3.0, 0.5)]:
        b = ref["mp_edges"](y, s2)[1]
        f = lambda t: ref["mp_fraction_above"](y, s2, t)
        m1 = _integral(f, 0.0, b, 1e-12)
        m2 = _integral(lambda t: 2 * t * f(t), 0.0, b, 1e-12)
        if not math.isclose(m1, s2, rel_tol=1e-7):
            fails.append(f"y={y}, sigma2={s2}: integral of the tail is {m1}, E[lambda] should be {s2}")
        if not math.isclose(m2, s2 * s2 * (1 + y), rel_tol=1e-7):
            fails.append(f"y={y}, sigma2={s2}: second moment {m2}, should be {s2 * s2 * (1 + y)}")
    return fails
