"""Independent oracle for quanto and composite options: priced under the FOREIGN measure, no drift adjustment.

A claim paying P domestic units at T is worth, in foreign currency, e^{-r_f T} E^f[P / X_T] (P / X_T foreign units),
i.e. X_0 e^{-r_f T} E^f[P / X_T] domestic. Under the foreign measure S has drift r_f - q, and 1/X (the domestic
currency's price in foreign units) has drift r_f - r_d, vol sigma_x and correlation -rho with S. The expectation is
done by conditioning on the stock's Brownian increment z: given z, 1/X_T is lognormal in an independent normal and
its conditional mean (or, for the composite, the conditional put-type expectation, via the oracle's decimal normal
cdf) is explicit; the outer integral over z is double-exponential quadrature in 40-digit decimals, cut at the
strike. X_0 = 1.37 is used where the answer must not depend on it."""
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


def _foreign(payoff_given_z, cuts, X0, T, r_d, r_f):
    return X0 * (-r_f * T).exp() * gauss_line(payoff_given_z, cuts)


def _setup(S, T, r_d, r_f, q, ss, sx, rho):
    sT = T.sqrt()
    lnS = lambda z: S.ln() + (r_f - q - ss * ss / 2) * T + ss * sT * z
    # ln(1/X_T) = -ln X0 + (r_f - r_d - sx^2/2) T + sx sqrt(T) (-rho z + sqrt(1 - rho^2) z')
    a = lambda z, X0: -X0.ln() + (r_f - r_d - sx * sx / 2) * T - sx * sT * rho * z
    v = sx * sT * (1 - rho * rho).sqrt()
    return sT, lnS, a, v


def _quanto(S, K, T, r_d, r_f, q, ss, sx, rho, call):
    X0 = Decimal("1.37")
    sT, lnS, a, v = _setup(S, T, r_d, r_f, q, ss, sx, rho)
    pay = (lambda s: max(s - K, Decimal(0))) if call else (lambda s: s)
    g = lambda z: pay(lnS(z).exp()) * (a(z, X0) + v * v / 2).exp()          # E[1/X_T | z] times the payoff
    cuts = [(K.ln() - lnS(Decimal(0))) / (ss * sT)] if call else []
    return _foreign(g, cuts, X0, T, r_d, r_f)


def quanto_forward(S, T, r_f, q, sigma_s, sigma_x, rho):
    with localcontext(CTX):
        S, T, r_f, q, ss, sx, rho = map(Decimal, (S, T, r_f, q, sigma_s, sigma_x, rho))
        r_d = Decimal("0.021")
        return float(_quanto(S, None, T, r_d, r_f, q, ss, sx, rho, False) * (r_d * T).exp())


def quanto_call(S, K, T, r_d, r_f, q, sigma_s, sigma_x, rho):
    with localcontext(CTX):
        return float(_quanto(*map(Decimal, (S, K, T, r_d, r_f, q, sigma_s, sigma_x, rho)), True))


def compo_call(S, X, K, T, r_d, r_f, q, sigma_s, sigma_x, rho):
    with localcontext(CTX):
        S, X0, K, T, r_d, r_f, q, ss, sx, rho = map(Decimal, (S, X, K, T, r_d, r_f, q, sigma_s, sigma_x, rho))
        sT, lnS, a, v = _setup(S, T, r_d, r_f, q, ss, sx, rho)

        def g(z):
            # E[(S_T - K Y)^+ | z] with Y = 1/X_T = exp(a + v z'): a put-type expectation on the lognormal Y
            s, m = lnS(z).exp(), a(z, X0)
            if v == 0:
                return max(s - K * m.exp(), Decimal(0))
            d = ((s / K).ln() - m) / v                  # z' < d  <=>  K Y < s
            return s * ncdf(d) - K * (m + v * v / 2).exp() * ncdf(d - v)
        return float(_foreign(g, [], X0, T, r_d, r_f))


def check(ref):
    fails = []
    for args in ((100, 100, 1, 0.03, 0.01, 0.0, 0.2, 0.1, 0.5), (50, 60, 2, 0.0, 0.04, 0.02, 0.3, 0.2, -0.7)):
        S, K, T, rd, rf, q, ss, sx, rho = args
        c = ref["quanto_call"](*args)
        if rho > 0 and c >= ref["quanto_call"](S, K, T, rd, rf, q, ss, sx, 0.0):
            fails.append("positive correlation should make the quanto call cheaper")
        if rho < 0 and c <= ref["quanto_call"](S, K, T, rd, rf, q, ss, sx, 0.0):
            fails.append("negative correlation should make the quanto call dearer")
    return fails
