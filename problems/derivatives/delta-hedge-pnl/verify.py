"""Independent oracle for discrete delta hedging, in 40-digit decimals.

No delta or gamma formulas: the call is priced with the Black-Scholes formula in decimals (own normal cdf), and
each delta and gamma is a central finite difference of that price in S (steps 1e-9 S and 1e-6 S, one Richardson
extrapolation). The P&L is not run through a cash account: it is computed from the gains formula
    P&L = C_0 e^{rT} + sum_i D_i (S_{i+1} - S_i e^{r dt}) e^{r (T - t_{i+1})} - (S_N - K)^+,
which is what the self-financing account adds up to. check() tests the theory: on paths with realised vol well
above (below) the hedging vol the P&L is negative (positive), and the gamma-theta estimate tracks the P&L as the
hedge gets finer."""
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


def _price(S, K, tau, r, sig):
    sd = sig * tau.sqrt()
    d1 = ((S / K).ln() + (r + sig * sig / 2) * tau) / sd
    return S * ncdf(d1) - K * (-r * tau).exp() * ncdf(d1 - sd)


def _delta(S, K, tau, r, sig):
    c = lambda h: (_price(S + h, K, tau, r, sig) - _price(S - h, K, tau, r, sig)) / (2 * h)
    h = S * Decimal("1e-9")
    return (4 * c(h) - c(2 * h)) / 3


def _gamma(S, K, tau, r, sig):
    c = lambda h: (_price(S + h, K, tau, r, sig) - 2 * _price(S, K, tau, r, sig) + _price(S - h, K, tau, r, sig)) / (h * h)
    h = S * Decimal("1e-6")
    return (4 * c(h) - c(2 * h)) / 3


def _pnl(path, K, T, r, sp, sh):
    P = [Decimal(x) for x in path]
    K, T, r, sp, sh = map(Decimal, (K, T, r, sp, sh))
    n = len(P) - 1
    dt = T / n
    g = (r * dt).exp()
    v = _price(P[0], K, T, r, sp) * (r * T).exp()
    for i in range(n):
        D = _delta(P[i], K, T - i * dt, r, sh)
        v += D * (P[i + 1] - P[i] * g) * (r * (T - (i + 1) * dt)).exp()
    return v - max(P[-1] - K, Decimal(0))


def hedge_pnl(path, K, T, r, sigma):
    with localcontext(CTX):
        return float(_pnl(path, K, T, r, sigma, sigma))


def hedge_pnl_two_vols(path, K, T, r, sigma_price, sigma_hedge):
    with localcontext(CTX):
        return float(_pnl(path, K, T, r, sigma_price, sigma_hedge))


def gamma_theta_estimate(path, K, T, r, sigma):
    with localcontext(CTX):
        P = [Decimal(x) for x in path]
        K, T, r, s = map(Decimal, (K, T, r, sigma))
        n = len(P) - 1
        dt = T / n
        tot = Decimal(0)
        for i in range(n):
            R = P[i + 1] / P[i] - 1
            tot += _gamma(P[i], K, T - i * dt, r, s) * P[i] ** 2 * (s * s * dt - R * R) / 2 * (r * (T - (i + 1) * dt)).exp()
        return float(tot)


def check(ref):
    import random
    fails = []

    def gbm(seed, n, vol):
        rng = random.Random(seed)
        out = [100.0]
        for _ in range(n):
            out.append(out[-1] * math.exp(-vol * vol / 2 / n + vol / math.sqrt(n) * rng.gauss(0, 1)))
        return out
    for seed in range(5):
        if ref["hedge_pnl"](gbm(seed, 250, 0.6), 100, 1, 0.0, 0.2) >= 0:
            fails.append("hedging at 20% while the stock moves at 60% did not lose money")
        if ref["hedge_pnl"](gbm(seed, 250, 0.05), 100, 1, 0.0, 0.3) <= 0:
            fails.append("hedging at 30% while the stock moves at 5% did not make money")
        p = gbm(seed + 10, 1000, 0.25)
        a, b = ref["hedge_pnl"](p, 100, 1, 0.01, 0.2), ref["gamma_theta_estimate"](p, 100, 1, 0.01, 0.2)
        if abs(a - b) > 0.15 * max(abs(a), 0.5):
            fails.append(f"gamma-theta estimate {b} far from the P&L {a} on a daily-ish hedge")
    return fails
