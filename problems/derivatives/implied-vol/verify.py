"""Independent oracle for implied volatility, in 40-digit decimals.

The given price is taken at its exact binary value. No parity conversion and no log-space bracket: the oracle
bisects on sigma itself, over [0, 60], for the price of the option AS GIVEN (call or put, in or out of the money),
with the Black-Scholes formula evaluated in decimals with the oracle's own normal cdf (erf series and the erfc
continued fraction), 250 halvings. "No vol" is decided by comparing the price with the bounds in decimals. The
normal-model follow-up bisects the Bachelier price the same way. check() tests that implied_vol inverts the
reference pricer over a grid that includes deep wings and in-the-money options."""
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


def _bs(S, K, T, r, q, sig, kind):
    if sig == 0:
        f = S * (-q * T).exp() - K * (-r * T).exp()
        return max(f, Decimal(0)) if kind == "call" else max(-f, Decimal(0))
    sd = sig * T.sqrt()
    d1 = ((S / K).ln() + (r - q + sig * sig / 2) * T) / sd
    d2 = d1 - sd
    if kind == "call":
        return S * (-q * T).exp() * ncdf(d1) - K * (-r * T).exp() * ncdf(d2)
    return K * (-r * T).exp() * ncdf(-d2) - S * (-q * T).exp() * ncdf(-d1)


def _bisect(f, target, lo, hi, n=250):
    for _ in range(n):
        mid = (lo + hi) / 2
        if f(mid) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def implied_vol(price, S, K, T, r, q, kind):
    with localcontext(CTX):
        P = Decimal(price)
        S, K, T, r, q = map(Decimal, (S, K, T, r, q))
        fs, fk = S * (-q * T).exp(), K * (-r * T).exp()
        lower = max(fs - fk, Decimal(0)) if kind == "call" else max(fk - fs, Decimal(0))
        upper = fs if kind == "call" else fk
        if not lower < P < upper:
            return None
        return float(_bisect(lambda s: _bs(S, K, T, r, q, s, kind), P, Decimal(0), Decimal(60)))


def implied_normal_vol(price, F, K, T, r, kind):
    with localcontext(CTX):
        P, F, K, T, r = map(Decimal, (price, F, K, T, r))
        U = P * (r * T).exp()
        if not U > (max(F - K, Decimal(0)) if kind == "call" else max(K - F, Decimal(0))):
            return None

        def bach(sig):
            sd = sig * T.sqrt()
            if sd == 0:
                return max(F - K, Decimal(0)) if kind == "call" else max(K - F, Decimal(0))
            d = (F - K) / sd
            n = (-(d * d) / 2).exp() / (2 * PI).sqrt()
            return (F - K) * ncdf(d) + sd * n if kind == "call" else (K - F) * ncdf(-d) + sd * n
        hi = Decimal(1)
        while bach(hi) < U:
            hi *= 2
        return float(_bisect(bach, U, Decimal(0), hi))


def check(ref):
    fails = []
    N = lambda x: 0.5 * math.erfc(-x / math.sqrt(2))
    for S, K, T, r, q, v, kind in ((100, 30, 1, 0.05, 0, 0.3, "call"), (100, 300, 0.5, 0.0, 0.0, 0.25, "call"),
                                   (100, 140, 2, 0.06, 0.02, 0.4, "put"), (100, 100, 0.01, 0.0, 0.0, 0.8, "put")):
        sd = v * math.sqrt(T)
        d1 = (math.log(S / K) + (r - q + v * v / 2) * T) / sd
        c = S * math.exp(-q * T) * N(d1) - K * math.exp(-r * T) * N(d1 - sd)
        p = c - S * math.exp(-q * T) + K * math.exp(-r * T)
        if kind == "put":
            p = K * math.exp(-r * T) * N(-(d1 - sd)) - S * math.exp(-q * T) * N(-d1)
        got = ref["implied_vol"](c if kind == "call" else p, S, K, T, r, q, kind)
        if got is None or abs(got - v) > 1e-6 * v:
            fails.append(f"implied_vol does not invert the price at K={K}: {got} vs {v}")
    return fails
