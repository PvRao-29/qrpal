"""Independent oracle for CRR trees: no backward induction.

The n-step tree price is the binomial sum e^{-rT} sum_j C(n, j) p^j (1 - p)^(n - j) payoff(S u^(2j - n)) with exact
integer binomial coefficients (math.comb) and 40-digit decimal powers. The Black-Scholes price in crr_error is the
payoff integrated against the lognormal density (double-exponential quadrature in decimals), not the closed form.
check() tests that the error at the money alternates in sign between even and odd n, shrinks like 1/n, and that
averaging neighbours reduces it."""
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


def _tree(S, K, T, r, q, sigma, n, kind):
    S, K, T, r, q, sig = map(Decimal, (S, K, T, r, q, sigma))
    dt = T / n
    u = (sig * dt.sqrt()).exp()
    d = 1 / u
    p = (((r - q) * dt).exp() - d) / (u - d)
    if not 0 < p < 1:
        return None
    tot = Decimal(0)
    for j in range(n + 1):
        x = S * u ** (2 * j - n)
        pay = max(x - K, Decimal(0)) if kind == "call" else max(K - x, Decimal(0))
        if pay:
            tot += math.comb(n, j) * p ** j * (1 - p) ** (n - j) * pay
    return (-r * T).exp() * tot


def _bs(S, K, T, r, q, sigma, kind):
    S, K, T, r, q, sig = map(Decimal, (S, K, T, r, q, sigma))
    pay = (lambda x: max(x - K, Decimal(0))) if kind == "call" else (lambda x: max(K - x, Decimal(0)))
    return (-r * T).exp() * lognormal_expect(pay, [K], S, T, r - q, sig)


def crr_price(S, K, T, r, q, sigma, n, kind):
    with localcontext(CTX):
        v = _tree(S, K, T, r, q, sigma, n, kind)
        return None if v is None else float(v)


def crr_error(S, K, T, r, q, sigma, n, kind):
    with localcontext(CTX):
        v = _tree(S, K, T, r, q, sigma, n, kind)
        return None if v is None else float(v - _bs(S, K, T, r, q, sigma, kind))


def crr_smoothed(S, K, T, r, q, sigma, n, kind):
    with localcontext(CTX):
        a, b = _tree(S, K, T, r, q, sigma, n, kind), _tree(S, K, T, r, q, sigma, n + 1, kind)
        return None if a is None or b is None else float((a + b) / 2)


def check(ref):
    fails = []
    e = lambda n: ref["crr_error"](100, 100, 1, 0.0, 0.0, 0.2, n, "call")
    for n in (50, 51, 200, 201):
        if e(n) * e(n + 1) >= 0:
            fails.append(f"at the money the error does not change sign between n = {n} and {n + 1}")
    if not 3 < abs(e(100)) / abs(e(400)) < 5:
        fails.append("the error does not shrink like 1/n")
    sm = ref["crr_smoothed"](100, 100, 1, 0.0, 0.0, 0.2, 100, "call") - ref["crr_price"](100, 100, 1, 0.0, 0.0, 0.2, 2000, "call")
    if abs(sm) > abs(e(100)) / 5:
        fails.append("averaging neighbours does not reduce the error")
    return fails
