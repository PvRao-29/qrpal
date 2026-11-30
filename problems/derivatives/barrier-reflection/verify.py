"""Independent oracle for barrier options: no closed form, no normal cdf.

The killed density of X_T = ln(S_T/S) on paths whose minimum stays above b = ln(B/S) is
    p(x) = phi_T(x - nu T) - e^{2 nu b / sigma^2} phi_T(x - 2b - nu T),
the method of images for Brownian motion with drift nu = r - q - sigma^2/2. The knock-out is the payoff integrated
against p over x > max(b, ln(K/S)) in 40-digit decimals (double-exponential quadrature, two Gaussian integrals
with their own cut points); the vanilla is the same integral without the image term, and the knock-in is their
difference. The touch probability is P(X_T <= b) plus the image mass above b, both by quadrature. check() tests that
the knock-out never exceeds the vanilla, decreases as the barrier rises, and tends to the vanilla as B -> 0."""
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


def _parts(S, K, B, T, r, q, sigma):
    S, K, B, T, r, q, sig = map(Decimal, (S, K, B, T, r, q, sigma))
    s = sig * T.sqrt()
    nu = r - q - sig * sig / 2
    b, k = (B / S).ln(), (K / S).ln()
    lo = max(b, k)
    pay = lambda x: S * x.exp() - K if x > lo else Decimal(0)
    vanilla = gauss_line(lambda z: max(S * (nu * T + s * z).exp() - K, Decimal(0)), [(k - nu * T) / s])
    direct = gauss_line(lambda z: pay(nu * T + s * z), [(lo - nu * T) / s])
    image = gauss_line(lambda z: pay(2 * b + nu * T + s * z), [(lo - 2 * b - nu * T) / s])
    disc = (-r * T).exp()
    return disc * vanilla, disc * (direct - (2 * nu * b / (sig * sig)).exp() * image)


def down_and_out_call(S, K, B, T, r, q, sigma):
    if S <= B:
        return 0.0
    with localcontext(CTX):
        return float(_parts(S, K, B, T, r, q, sigma)[1])


def down_and_in_call(S, K, B, T, r, q, sigma):
    with localcontext(CTX):
        if S <= B:
            S_, K_, T_, r_, q_, sig = map(Decimal, (S, K, T, r, q, sigma))
            s, nu = sig * T_.sqrt(), r_ - q_ - sig * sig / 2
            k = (K_ / S_).ln()
            return float((-r_ * T_).exp() * gauss_line(lambda z: max(S_ * (nu * T_ + s * z).exp() - K_, Decimal(0)),
                                                       [(k - nu * T_) / s]))
        v, o = _parts(S, K, B, T, r, q, sigma)
        return float(v - o)


def barrier_hit_prob(S, B, T, r, q, sigma):
    if S <= B:
        return 1.0
    with localcontext(CTX):
        S, B, T, r, q, sig = map(Decimal, (S, B, T, r, q, sigma))
        s = sig * T.sqrt()
        nu = r - q - sig * sig / 2
        b = (B / S).ln()
        below = gauss_line(lambda z: Decimal(1) if nu * T + s * z <= b else Decimal(0), [(b - nu * T) / s])
        image = gauss_line(lambda z: Decimal(1) if 2 * b + nu * T + s * z > b else Decimal(0), [(-b - nu * T) / s])
        return float(below + (2 * nu * b / (sig * sig)).exp() * image)


def check(ref):
    fails = []
    for S, K, T, r, q, v in ((100, 100, 1, 0.05, 0, 0.2), (50, 60, 2, 0.02, 0.03, 0.4)):
        van = ref["down_and_in_call"](S, K, S, T, r, q, v)
        prev = None
        for B in (1, 20, 50, 80, 90, 95, 99):
            B = B * S / 100
            o = ref["down_and_out_call"](S, K, B, T, r, q, v)
            if o > van + 1e-12 or o < -1e-12:
                fails.append(f"knock-out {o} outside [0, vanilla {van}] at B={B}")
            if prev is not None and o > prev + 1e-12:
                fails.append("knock-out increases as the barrier rises")
            prev = o
        if abs(ref["down_and_out_call"](S, K, S * 1e-3, T, r, q, v) - van) > 1e-9 * van:
            fails.append("knock-out with a far barrier differs from the vanilla")
    return fails
