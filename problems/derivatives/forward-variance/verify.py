"""Independent oracle for forward variance, in exact rational and 40-digit decimal arithmetic.

No difference formula: the piecewise-constant instantaneous variances v_0, ..., v_{n-1} are the solution of the
lower-triangular system  sum_{j <= i} v_j (T_j - T_{j-1}) = sigma_i^2 T_i, solved by forward substitution in
fractions. Interpolation integrates that piecewise-constant variance from 0 to t (pieces extended flat at both ends)
and divides by t. The forward-start price is the payoff (R - k)^+ integrated against the lognormal density of the
return R = S_{T_b}/S_{T_a} (variance from the same integral), in decimals, times S e^{-q T_a}. check() tests that
interp_vol reproduces every pillar and that total variance from the reference is non-decreasing on a
calendar-arbitrage-free curve."""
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

from fractions import Fraction as Fr


def _inst(Ts, vols):
    T = [Fr(0)] + [Fr(x) for x in Ts]
    rhs = [Fr(v) ** 2 * Fr(t) for v, t in zip(vols, Ts)]
    v = []
    for i in range(len(Ts)):
        v.append((rhs[i] - sum(v[j] * (T[j + 1] - T[j]) for j in range(i))) / (T[i + 1] - T[i]))
    return T, v


def _integral(Ts, vols, t):
    T, v = _inst(Ts, vols)
    t = Fr(t)
    tot, seg = Fr(0), len(v) - 1
    for i in range(len(v)):
        lo, hi = T[i], T[i + 1] if i < len(v) - 1 else max(T[i + 1], t)
        if t > lo:
            tot += v[i] * (min(t, hi) - lo)
        if lo < t <= hi:
            seg = i
    return tot, v[seg]


def forward_vols(Ts, vols):
    _, v = _inst(Ts, vols)
    with localcontext(CTX):
        return [None if x < 0 else float((Decimal(x.numerator) / Decimal(x.denominator)).sqrt()) for x in v]


def interp_vol(Ts, vols, t):
    w, seg = _integral(Ts, vols, t)
    if seg < 0 or w < 0:
        return None
    with localcontext(CTX):
        return float((Decimal(w.numerator) / Decimal(w.denominator) / Decimal(t)).sqrt())


def forward_start_call(S, k, Ta, Tb, r, q, Ts, vols):
    var = _integral(Ts, vols, Tb)[0] - _integral(Ts, vols, Ta)[0]
    if var <= 0:
        return None
    with localcontext(CTX):
        tau = Decimal(Tb) - Decimal(Ta)
        sig = (Decimal(var.numerator) / Decimal(var.denominator) / tau).sqrt()
        K, r_, q_ = Decimal(k), Decimal(r), Decimal(q)
        unit = (-r_ * tau).exp() * lognormal_expect(lambda x: max(x - K, Decimal(0)), [K], Decimal(1), tau, r_ - q_, sig)
        return float(Decimal(S) * (-q_ * Decimal(Ta)).exp() * unit)


def check(ref):
    import random
    fails = []
    rng = random.Random(3)
    for _ in range(20):
        Ts = sorted({round(rng.uniform(0.05, 5), 3) for _ in range(6)})
        w, prev, vols = 0.0, 0.0, []
        for t in Ts:
            w += rng.uniform(0.01, 0.1) * (t - prev)
            prev = t
            vols.append((w / t) ** 0.5)
        for T, v in zip(Ts, vols):
            if abs(ref["interp_vol"](Ts, vols, T) - v) > 1e-12:
                fails.append("interp_vol does not return the pillar vol")
        grid = [0.01 * i for i in range(1, 700)]
        tv = [ref["interp_vol"](Ts, vols, x) ** 2 * x for x in grid]
        if any(b < a - 1e-12 for a, b in zip(tv, tv[1:])):
            fails.append("interpolated total variance decreases")
    return fails[:3]
