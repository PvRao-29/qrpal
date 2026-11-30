"""Independent oracle for digitals: no closed form and no normal cdf.

Every price is the discounted payoff integrated against the lognormal density in 40-digit decimals (double-
exponential quadrature in the driving normal, cut at every kink or jump of the payoff): the indicator for the cash
digital, S_T times the indicator for the asset digital, and the spread's own payoff (a ramp from K - eps to K, then
flat) for call_spread_digital. smile_digital: the market's call price C(K') = BS(K', sigma + skew (K' - K)), each
priced by the same integral, differentiated in K' by central differences with Richardson extrapolation
(steps 1e-5 K and 2e-5 K). check() tests that the spread over-replicates and decreases to the digital."""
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


def _call(S, K, T, r, q, sig):
    return (-r * T).exp() * lognormal_expect(lambda x: max(x - K, Decimal(0)), [K], S, T, r - q, sig)


def digital_prices(S, K, T, r, q, sigma):
    with localcontext(CTX):
        S, K, T, r, q, sig = map(Decimal, (S, K, T, r, q, sigma))
        disc = (-r * T).exp()
        cash = disc * lognormal_expect(lambda x: Decimal(1) if x > K else Decimal(0), [K], S, T, r - q, sig)
        asset = disc * lognormal_expect(lambda x: x if x > K else Decimal(0), [K], S, T, r - q, sig)
        return [float(cash), float(asset)]


def call_spread_digital(S, K, T, r, q, sigma, eps):
    with localcontext(CTX):
        S, K, T, r, q, sig, e = map(Decimal, (S, K, T, r, q, sigma, eps))
        pay = lambda x: min(max(x - K + e, Decimal(0)), e) / e
        return float((-r * T).exp() * lognormal_expect(pay, [K - e, K], S, T, r - q, sig))


def smile_digital(S, K, T, r, q, sigma, skew):
    with localcontext(CTX):
        S, K, T, r, q, sig, s = map(Decimal, (S, K, T, r, q, sigma, skew))
        C = lambda k: _call(S, k, T, r, q, sig + s * (k - K))
        d = lambda h: -(C(K + h) - C(K - h)) / (2 * h)
        h = K * Decimal("1e-5")
        return float((4 * d(h) - d(2 * h)) / 3)


def check(ref):
    fails = []
    for S, K, T, r, q, v in ((100, 100, 1, 0.0, 0.0, 0.2), (80, 95, 0.3, 0.05, 0.02, 0.4), (150, 100, 4, 0.03, 0.0, 0.25)):
        dig = ref["digital_prices"](S, K, T, r, q, v)[0]
        prev = None
        for eps in (K * 0.2, K * 0.05, K * 0.01, K * 0.001):
            sp = ref["call_spread_digital"](S, K, T, r, q, v, eps)
            if sp < dig - 1e-12:
                fails.append(f"call spread {sp} below the digital {dig} (eps {eps})")
            if prev is not None and sp > prev + 1e-12:
                fails.append("call spread does not decrease as eps shrinks")
            prev = sp
        if abs(prev - dig) > 5e-3 * dig + 1e-9:
            fails.append(f"tight spread {prev} far from the digital {dig}")
    return fails
