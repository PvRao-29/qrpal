"""Independent oracle for the exchange option: two-asset expectation by conditioning, no change of numeraire.

Under the risk-neutral measure (with an arbitrary rate; the oracle uses r = 0.037 and discounts, so a missing
rate cancellation would show), write W1 = rho W2 + sqrt(1 - rho^2) W'. Conditional on W2 = sqrt(T) z, asset 1 is
lognormal in the independent W' and the inner expectation of (S1_T - S2_T)^+ is a one-asset Black-Scholes
expectation (evaluated with the oracle's decimal normal cdf); the outer expectation over z is done by
double-exponential quadrature in 40-digit decimals. When sqrt(1 - rho^2) sigma1 = 0 the payoff is integrated over z
directly, cut at its kink. Deltas: central finite differences of that price with Richardson extrapolation."""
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


R = Decimal("0.037")


def _price(S1, S2, T, q1, q2, s1, s2, rho):
    sT = T.sqrt()
    v = s1 * (1 - rho * rho).sqrt() * sT if abs(rho) < 1 else Decimal(0)
    m2 = (R - q2 - s2 * s2 / 2) * T
    m1 = (R - q1 - s1 * s1 / 2) * T

    def inner(z):
        x2 = S2 * (m2 + s2 * sT * z).exp()
        # ln S1_T = ln S1 + m1 + s1 rho sqrt(T) z + v z',  z' independent
        a = S1 * (m1 + s1 * rho * sT * z).exp()                 # median of S1_T given z
        if v == 0:
            return max(a - x2, Decimal(0))
        fwd = a * (v * v / 2).exp()
        d1 = ((fwd / x2).ln() + v * v / 2) / v
        return fwd * ncdf(d1) - x2 * ncdf(d1 - v)
    cuts = []
    if v == 0:
        # kink where ln S1 + m1 + s1 rho sT z = ln S2 + m2 + s2 sT z
        slope = (s1 * rho - s2) * sT
        if slope != 0:
            cuts.append(((S2 / S1).ln() + m2 - m1) / slope)
    return (-R * T).exp() * gauss_line(inner, cuts)


def _args(*a):
    return [Decimal(x) for x in a]


def exchange_option(S1, S2, T, q1, q2, sigma1, sigma2, rho):
    with localcontext(CTX):
        return float(_price(*_args(S1, S2, T, q1, q2, sigma1, sigma2, rho)))


def exchange_deltas(S1, S2, T, q1, q2, sigma1, sigma2, rho):
    with localcontext(CTX):
        a = _args(S1, S2, T, q1, q2, sigma1, sigma2, rho)

        def d(idx):
            def f(h):
                up, dn = list(a), list(a)
                up[idx] += h
                dn[idx] -= h
                return (_price(*up) - _price(*dn)) / (2 * h)
            h = a[idx] * Decimal("1e-6")
            return float((4 * f(h) - f(2 * h)) / 3)
        return [d(0), d(1)]


def best_of_two(S1, S2, T, q1, q2, sigma1, sigma2, rho):
    with localcontext(CTX):
        a = _args(S1, S2, T, q1, q2, sigma1, sigma2, rho)
        return float(a[1] * (-a[4] * a[2]).exp() + _price(*a))


def check(ref):
    fails = []
    for args in ((100, 90, 1, 0.01, 0.02, 0.3, 0.2, 0.4), (50, 70, 3, 0.0, 0.03, 0.5, 0.1, -0.6)):
        v = ref["exchange_option"](*args)
        d1, d2 = ref["exchange_deltas"](*args)
        if abs(args[0] * d1 + args[1] * d2 - v) > 1e-9 * v:
            fails.append("Euler's theorem fails: V != S1 dV/dS1 + S2 dV/dS2")
        swap = (args[1], args[0], args[2], args[4], args[3], args[6], args[5], args[7])
        par = v - ref["exchange_option"](*swap) - (args[0] * math.exp(-args[3] * args[2]) - args[1] * math.exp(-args[4] * args[2]))
        if abs(par) > 1e-9 * args[0]:
            fails.append("exchange parity fails: V(1 for 2) - V(2 for 1) != F1 - F2")
    return fails
