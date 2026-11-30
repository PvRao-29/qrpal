"""Independent oracle for Black-76 and Bachelier: no closed form, no normal cdf.

Black-76: the payoff integrated against the lognormal density of F_T with mean F (zero drift), in 40-digit
decimals by double-exponential quadrature cut at the strike, then discounted. Greeks: central finite differences
of that integral in F and sigma (steps 1e-6 relative, one Richardson extrapolation). Bachelier: the payoff
integrated against the normal density of F_T. check() tests that black76 equals a Black-Scholes price with q = r,
and Bachelier put-call parity."""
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


def _b76(F, K, T, r, sig, kind):
    pay = (lambda x: max(x - K, Decimal(0))) if kind == "call" else (lambda x: max(K - x, Decimal(0)))
    return (-r * T).exp() * lognormal_expect(pay, [K], F, T, Decimal(0), sig)


def black76(F, K, T, r, sigma, kind):
    with localcontext(CTX):
        return float(_b76(*map(Decimal, (F, K, T, r, sigma)), kind))


def black76_greeks(F, K, T, r, sigma, kind):
    with localcontext(CTX):
        F, K, T, r, sig = map(Decimal, (F, K, T, r, sigma))
        hF, hs = F * Decimal("1e-5"), sig * Decimal("1e-6")
        d1 = lambda f, h: (4 * (f(h) - f(-h)) / (2 * h) - (f(2 * h) - f(-2 * h)) / (4 * h)) / 3
        pf = lambda e: _b76(F + e, K, T, r, sig, kind)
        ps = lambda e: _b76(F, K, T, r, sig + e, kind)
        g = lambda h: (pf(h) - 2 * pf(Decimal(0)) + pf(-h)) / (h * h)
        return {"delta": float(d1(pf, hF)), "gamma": float((4 * g(hF) - g(2 * hF)) / 3), "vega": float(d1(ps, hs))}


def bachelier(F, K, T, r, sigma_n, kind):
    with localcontext(CTX):
        F, K, T, r, s = map(Decimal, (F, K, T, r, sigma_n))
        sd = s * T.sqrt()
        pay = (lambda x: max(x - K, Decimal(0))) if kind == "call" else (lambda x: max(K - x, Decimal(0)))
        return float((-r * T).exp() * gauss_line(lambda z: pay(F + sd * z), [(K - F) / sd]))


def check(ref):
    fails = []
    N = lambda x: 0.5 * math.erfc(-x / math.sqrt(2))
    for S, K, T, r, q, v in ((100, 90, 1, 0.05, 0.02, 0.2), (40, 50, 0.3, 0.01, 0.0, 0.45)):
        sd = v * math.sqrt(T)
        d1 = (math.log(S / K) + (r - q + v * v / 2) * T) / sd
        bs = S * math.exp(-q * T) * N(d1) - K * math.exp(-r * T) * N(d1 - sd)
        b = ref["black76"](S * math.exp((r - q) * T), K, T, r, v, "call")
        if abs(b - bs) > 1e-9 * bs:
            fails.append(f"black76 with F = S e^((r-q)T) gives {b}, Black-Scholes {bs}")
    for F, K, T, r, s in ((0.5, 0.2, 1, 0.03, 0.4), (-1, 1, 2, 0.0, 1.0)):
        c, p = ref["bachelier"](F, K, T, r, s, "call"), ref["bachelier"](F, K, T, r, s, "put")
        if abs(c - p - math.exp(-r * T) * (F - K)) > 1e-12:
            fails.append("Bachelier put-call parity fails")
    return fails
