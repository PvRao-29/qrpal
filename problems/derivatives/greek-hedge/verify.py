"""Independent oracle for gamma-vega-delta hedging, in 40-digit decimals.

No Greek formulas: every option is priced with the Black-Scholes formula in decimals (the oracle's own normal cdf),
and its delta, gamma and vega are central finite differences of that price (steps 1e-8 S and 1e-8 sigma, one
Richardson extrapolation). The book's Greeks are sums over positions. neutralize: the two hedge quantities come
from Gaussian elimination with partial pivoting on the 2x2 system, and the singular case is the same relative
determinant test done in decimals. check() tests that the reference's hedged book (book plus its hedges) has
gamma, vega and delta all below 1e-8 in absolute value, measured by the reference's own book_greeks."""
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


def _price(S, K, T, r, q, sig, kind):
    sd = sig * T.sqrt()
    d1 = ((S / K).ln() + (r - q + sig * sig / 2) * T) / sd
    d2 = d1 - sd
    if kind == "call":
        return S * (-q * T).exp() * ncdf(d1) - K * (-r * T).exp() * ncdf(d2)
    return K * (-r * T).exp() * ncdf(-d2) - S * (-q * T).exp() * ncdf(-d1)


def _g(S, K, T, r, q, sig, kind):
    S, K, T, r, q, sig = map(Decimal, (S, K, T, r, q, sig))
    p = lambda s, v: _price(s, K, T, r, q, v, kind)
    hs, hv = S * Decimal("1e-8"), sig * Decimal("1e-8")
    rich = lambda f, h: (4 * f(h) - f(2 * h)) / 3
    delta = rich(lambda h: (p(S + h, sig) - p(S - h, sig)) / (2 * h), hs)
    gamma = rich(lambda h: (p(S + h, sig) - 2 * p(S, sig) + p(S - h, sig)) / (h * h), hs * 1000)
    vega = rich(lambda h: (p(S, sig + h) - p(S, sig - h)) / (2 * h), hv)
    return {"value": p(S, sig), "delta": delta, "gamma": gamma, "vega": vega}


def _book(S, r, q, sigma, book):
    tot = {k: Decimal(0) for k in ("value", "delta", "gamma", "vega")}
    for kind, K, T, qty in book:
        g = _g(S, K, T, r, q, sigma, kind)
        for k in tot:
            tot[k] += Decimal(qty) * g[k]
    return tot


def book_greeks(S, r, q, sigma, book):
    with localcontext(CTX):
        return {k: float(v) for k, v in _book(S, r, q, sigma, book).items()}


def _solve2(A, b):
    (a, c), (e, f) = A
    if abs(e) > abs(a):                      # partial pivoting
        (a, c), (e, f), b = (e, f), (a, c), [b[1], b[0]]
    m = e / a
    f2, b2 = f - m * c, b[1] - m * b[0]
    y = b2 / f2
    return [(b[0] - c * y) / a, y]


def neutralize(S, r, q, sigma, book, hedge1, hedge2):
    with localcontext(CTX):
        b = _book(S, r, q, sigma, book)
        h1, h2 = _g(S, hedge1[1], hedge1[2], r, q, sigma, hedge1[0]), _g(S, hedge2[1], hedge2[2], r, q, sigma, hedge2[0])
        a, c, e, f = h1["gamma"], h2["gamma"], h1["vega"], h2["vega"]
        if abs(a * f - c * e) <= Decimal("1e-9") * (abs(a * f) + abs(c * e)):
            return None
        n1, n2 = _solve2([[a, c], [e, f]], [-b["gamma"], -b["vega"]])
        return [float(n1), float(n2), float(-(b["delta"] + n1 * h1["delta"] + n2 * h2["delta"]))]


def gamma_hedge(S, r, q, sigma, book, hedge):
    with localcontext(CTX):
        b = _book(S, r, q, sigma, book)
        h = _g(S, hedge[1], hedge[2], r, q, sigma, hedge[0])
        n = -b["gamma"] / h["gamma"]
        return [float(n), float(-(b["delta"] + n * h["delta"]))]


def check(ref):
    fails = []
    S, r, q, v = 100, 0.03, 0.01, 0.25
    book = [["call", 100, 1, -10], ["put", 90, 0.5, 25], ["call", 120, 2, -5]]
    h1, h2 = ["put", 95, 0.25], ["call", 105, 1.5]
    n1, n2, sh = ref["neutralize"](S, r, q, v, book, h1, h2)
    g = ref["book_greeks"](S, r, q, v, book + [h1 + [n1], h2 + [n2]])
    if abs(g["gamma"]) > 1e-8 or abs(g["vega"]) > 1e-8 or abs(g["delta"] + sh) > 1e-8:
        fails.append(f"hedged book is not neutral: {g}, shares {sh}")
    return fails
