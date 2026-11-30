"""Independent oracle for the Asian problems, in 40-digit decimals.

geometric_asian_call: no closed-form moments and no normal cdf. The mean and variance of ln G are summed term by
term from the path model (mean: (1/n) sum of the drifts nu t_i; variance: sigma^2/n^2 sum_{i,j} min(t_i, t_j)), and
the payoff (e^y - K)^+ is integrated against that normal density by double-exponential quadrature.
asian_mc / asian_cv: each path is built in log space by cumulative sums (not by multiplying exponentials), the
regression coefficient comes from solving the 2x2 normal equations of Y on [1, G] by Cramer's rule, and the standard
errors are recomputed from the residuals. check() tests AM-GM (the arithmetic Asian is at least the geometric one),
that the control variate shrinks the standard error on correlated paths, and that the CV estimate agrees with the
plain estimate within a few standard errors."""
# ---- decimal double-exponential quadrature and normal cdf (oracle toolkit) ----
import math
from decimal import Decimal, Context, localcontext

CTX = Context(prec=40, Emin=-10 ** 6, Emax=10 ** 6)
PI = Decimal("3.141592653589793238462643383279502884197169399375105820974944592")
_H = 1 / 128
_HALF, _FIN = [], []


def _nodes():
    if not _HALF:
        with localcontext(CTX):
            hp = PI / 2
            for k in range(int(-5.2 / _H), int(2.2 / _H) + 1):
                t = Decimal(k) * Decimal(_H)
                et = t.exp()
                u = (hp * (et - 1 / et) / 2).exp()
                _HALF.append((u, hp * (et + 1 / et) / 2 * u))
            for k in range(int(-3.9 / _H), int(3.9 / _H) + 1):
                t = Decimal(k) * Decimal(_H)
                et = t.exp()
                u = (hp * (et - 1 / et) / 2).exp()
                x = (u - 1 / u) / (u + 1 / u)
                if abs(x) < 1:
                    _FIN.append((x, hp * (et + 1 / et) / 2 * (1 - x * x)))
    return _HALF, _FIN


def finite(g, a, b):
    """int_a^b g, g smooth on [a, b] (tanh-sinh)."""
    c, m = (a + b) / 2, (b - a) / 2
    return sum(g(c + m * x) * w for x, w in _nodes()[1]) * m * Decimal(_H)


def half(g, a, sgn, cap=Decimal(60)):
    """int from a to sgn * infinity of g, g smooth and decaying like a gaussian (exp-sinh); |z| > cap is dropped."""
    tot = Decimal(0)
    for u, w in _nodes()[0]:
        z = a + sgn * u
        if abs(z) > cap:
            continue
        tot += g(z) * w
    return tot * Decimal(_H)


def gauss_line(g, cuts, lim=Decimal(40)):
    """int over R of g(z) phi(z), g smooth between the cut points (clipped to [-lim, lim]); 0 is always a cut."""
    pts = sorted({max(min(Decimal(c), lim), -lim) for c in cuts} | {Decimal(0)})
    f = lambda z: g(z) * (-(z * z) / 2).exp() / (2 * PI).sqrt()
    tot = half(f, pts[0], -1) + half(f, pts[-1], 1)
    for a, b in zip(pts, pts[1:]):
        tot += finite(f, a, b)
    return tot


def lognormal_expect(payoff, kinks, S, T, mu, sig):
    """E[payoff(S_T)] for ln S_T ~ N(ln S + (mu - sig^2/2) T, sig^2 T), decimals in, decimal out."""
    sd = sig * T.sqrt()
    m = S.ln() + (mu - sig * sig / 2) * T
    cuts = [(Decimal(k).ln() - m) / sd for k in kinks if k > 0]
    return gauss_line(lambda z: payoff((m + sd * z).exp()), cuts)


def _erf_series(t):
    total, term, n = Decimal(0), t, 0
    eps = Decimal(10) ** (-(CTX.prec + 5))
    while True:
        add = term / (2 * n + 1)
        total += add
        if abs(add) < eps:
            break
        n += 1
        term = -term * t * t / n
    return 2 / PI.sqrt() * total


def _erfc_cf(t):
    """erfc for t >= 3 by its continued fraction (modified Lentz)."""
    tiny = Decimal("1e-300")
    f, C, Dd, k = t, t, Decimal(0), 1
    eps = Decimal(10) ** (-(CTX.prec - 2))
    while True:
        a = Decimal(k) / 2
        Dd = t + a * Dd
        Dd = tiny if Dd == 0 else Dd
        C = t + a / C
        C = tiny if C == 0 else C
        Dd = 1 / Dd
        delta = C * Dd
        f *= delta
        if abs(delta - 1) < eps:
            return (-(t * t)).exp() / PI.sqrt() / f
        k += 1


def erfc(t):
    if t < 0:
        return 2 - erfc(-t)
    return 1 - _erf_series(t) if t < 3 else _erfc_cf(t)


def ncdf(x):
    """Standard normal cdf in decimal: erf series below 3, continued fraction for the tail."""
    return erfc(-x / Decimal(2).sqrt()) / 2


def _geo(S, K, T, r, q, sig, n):
    ts = [T * i / n for i in range(1, n + 1)]
    nu = r - q - sig * sig / 2
    mu = S.ln() + sum(nu * t for t in ts) / n
    var = sig * sig * sum(min(a, b) for a in ts for b in ts) / (n * n)
    sd = var.sqrt()
    return (-r * T).exp() * gauss_line(lambda z: max((mu + sd * z).exp() - K, Decimal(0)), [(K.ln() - mu) / sd])


def geometric_asian_call(S, K, T, r, q, sigma, n):
    with localcontext(CTX):
        return float(_geo(*map(Decimal, (S, K, T, r, q, sigma)), n))


def _paths(S, K, T, r, q, sigma, normals):
    S, K, T, r, q, sig = map(Decimal, (S, K, T, r, q, sigma))
    n = len(normals[0])
    dt = T / n
    a, b = (r - q - sig * sig / 2) * dt, sig * dt.sqrt()
    disc = (-r * T).exp()
    Y, G = [], []
    for zs in normals:
        logs, x = [], S.ln()
        for z in zs:
            x += a + b * Decimal(z)
            logs.append(x)
        A = sum(l.exp() for l in logs) / n
        geo = (sum(logs) / n).exp()
        Y.append(disc * max(A - K, Decimal(0)))
        G.append(disc * max(geo - K, Decimal(0)))
    return Y, G


def _se(xs):
    m = len(xs)
    mean = sum(xs) / m
    return mean, (sum((x - mean) ** 2 for x in xs) / (m - 1) / m).sqrt()


def asian_mc(S, K, T, r, q, sigma, normals):
    with localcontext(CTX):
        mean, se = _se(_paths(S, K, T, r, q, sigma, normals)[0])
        return [float(mean), float(se)]


def asian_cv(S, K, T, r, q, sigma, normals):
    with localcontext(CTX):
        Y, G = _paths(S, K, T, r, q, sigma, normals)
        m = len(Y)
        sg, sgg, sy, syg = sum(G), sum(g * g for g in G), sum(Y), sum(y * g for y, g in zip(Y, G))
        det = m * sgg - sg * sg
        beta = (m * syg - sg * sy) / det if det > 0 else Decimal(0)
        exact = _geo(*map(Decimal, (S, K, T, r, q, sigma)), len(normals[0]))
        est = sy / m - beta * (sg / m - exact)
        return [float(est), float(_se([y - beta * g for y, g in zip(Y, G)])[1])]


def check(ref):
    import random
    fails = []
    rng = random.Random(8)
    Z = [[rng.gauss(0, 1) for _ in range(12)] for _ in range(3000)]
    for args in ((100, 100, 1, 0.05, 0.0, 0.2), (100, 90, 2, 0.02, 0.01, 0.4)):
        plain, cv = ref["asian_mc"](*args, Z), ref["asian_cv"](*args, Z)
        geo = ref["geometric_asian_call"](*args, 12)
        if plain[0] < geo - 4 * plain[1]:
            fails.append("arithmetic Asian estimate far below the geometric price (AM-GM)")
        if not cv[1] < plain[1] / 5:
            fails.append(f"control variate did not cut the standard error: {cv[1]} vs {plain[1]}")
        if abs(cv[0] - plain[0]) > 4 * plain[1]:
            fails.append("control-variate estimate inconsistent with the plain estimate")
    return fails
