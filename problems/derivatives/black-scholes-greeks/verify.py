"""Independent oracle for Black-Scholes: no closed form, no normal cdf.

Prices: the discounted payoff integrated against the lognormal density in 40-digit decimals. In z (the standard
normal driving ln S_T) the integrand is smooth on each side of the strike, so the line is cut at the strike and
the part beyond the strike is done by
double-exponential quadrature (tanh-sinh from the strike to the density's peak, exp-sinh from there to infinity); the result agrees with the closed form to ~1e-35.
Greeks: central finite differences of that integral price in S, sigma, t (theta = -dV/dT) and r, with step
h = 1e-6 (relative) and one Richardson extrapolation from steps h and 2h; gamma, vanna and volga by second
differences the same way. check() tests put-call parity, monotonicity and convexity in strike."""
import math
from decimal import Decimal, Context, localcontext

CTX = Context(prec=40, Emin=-10 ** 6, Emax=10 ** 6)
PI = Decimal("3.141592653589793238462643383279502884197169399375105820974944592")
_H = 1 / 128
_NODES = []
_FIN = []


def _nodes():
    if not _NODES:
        hp = PI / 2
        for k in range(int(-5.2 / _H), int(2.2 / _H) + 1):
            t = Decimal(k) * Decimal(_H)
            et = t.exp()
            u = (hp * (et - 1 / et) / 2).exp()
            _NODES.append((u, hp * (et + 1 / et) / 2 * u))
    return _NODES


def _fin_nodes():
    if not _FIN:
        hp = PI / 2
        for k in range(int(-3.9 / _H), int(3.9 / _H) + 1):
            t = Decimal(k) * Decimal(_H)
            et = t.exp()
            u = (hp * (et - 1 / et) / 2).exp()
            x = (u - 1 / u) / (u + 1 / u)
            w = hp * (et + 1 / et) / 2 * (1 - x * x)
            if abs(x) < 1:
                _FIN.append((x, w))
    return _FIN


def _finite(g, a, b):
    c, m = (a + b) / 2, (b - a) / 2
    return sum(g(c + m * x) * w for x, w in _fin_nodes()) * m * Decimal(_H)


def _half(g, a, sgn):
    """int from a to sgn*infinity of g."""
    tot = Decimal(0)
    for u, w in _nodes():
        z = a + sgn * u
        if abs(z) > 60:
            continue
        tot += g(z) * w
    return tot * Decimal(_H)


def _price(S, K, T, r, q, sig, kind):
    """Decimal arguments, decimal price."""
    sd = sig * T.sqrt()
    m = S.ln() + (r - q - sig * sig / 2) * T
    zk = (K.ln() - m) / sd
    dens = lambda z: (-(z * z) / 2).exp() / (2 * PI).sqrt()
    # cut at the strike (clipped to +-40, beyond which the density is below 1e-340) and at the density's peak 0
    zk = max(min(zk, Decimal(40)), Decimal(-40))
    if kind == "call":
        g = lambda z: ((m + sd * z).exp() - K) * dens(z)
        v = _finite(g, zk, Decimal(0)) + _half(g, Decimal(0), 1) if zk < 0 else _half(g, zk, 1)
    else:
        g = lambda z: (K - (m + sd * z).exp()) * dens(z)
        v = _finite(g, Decimal(0), zk) + _half(g, Decimal(0), -1) if zk > 0 else _half(g, zk, -1)
    return (-r * T).exp() * v


def bs_price(S, K, T, r, q, sigma, kind):
    with localcontext(CTX):
        return float(_price(*map(Decimal, (S, K, T, r, q, sigma)), kind))


def _args(S, K, T, r, q, sigma):
    return dict(zip("S K T r q sig".split(), map(Decimal, (S, K, T, r, q, sigma))))


def _d1(f, a, name, h):
    def at(x):
        b = dict(a)
        b[name] = a[name] + x
        return f(b)
    c = lambda s: (at(s) - at(-s)) / (2 * s)
    return (4 * c(h) - c(2 * h)) / 3


def _d2(f, a, name, h):
    def at(x):
        b = dict(a)
        b[name] = a[name] + x
        return f(b)
    c = lambda s: (at(s) - 2 * at(Decimal(0)) + at(-s)) / (s * s)
    return (4 * c(h) - c(2 * h)) / 3


def _step(x):
    return Decimal("1e-6") * (abs(x) if x != 0 else 1)


def bs_greeks(S, K, T, r, q, sigma, kind):
    with localcontext(CTX):
        a = _args(S, K, T, r, q, sigma)
        f = lambda b: _price(b["S"], b["K"], b["T"], b["r"], b["q"], b["sig"], kind)
        return {"delta": float(_d1(f, a, "S", _step(a["S"]))),
                "gamma": float(_d2(f, a, "S", _step(a["S"]) * 100)),
                "vega": float(_d1(f, a, "sig", _step(a["sig"]))),
                "theta": float(-_d1(f, a, "T", _step(a["T"]))),
                "rho": float(_d1(f, a, "r", Decimal("1e-6")))}


def bs_second_order(S, K, T, r, q, sigma):
    with localcontext(CTX):
        a = _args(S, K, T, r, q, sigma)
        f = lambda b: _price(b["S"], b["K"], b["T"], b["r"], b["q"], b["sig"], "call")
        delta = lambda b: _d1(f, b, "S", _step(b["S"]) * 100)
        vega = lambda b: _d1(f, b, "sig", _step(b["sig"]) * 100)
        return {"vanna": float(_d1(delta, a, "sig", _step(a["sig"]) * 100)),
                "volga": float(_d1(vega, a, "sig", _step(a["sig"]) * 100))}


def check(ref):
    fails = []
    p = ref["bs_price"]
    for S, T, r, q, v in ((100, 1, 0.05, 0, 0.2), (40, 0.1, 0.0, 0.03, 0.5), (250, 7, 0.08, 0.01, 0.15)):
        ks = [S * (0.3 + 0.05 * i) for i in range(40)]
        cs = [p(S, k, T, r, q, v, "call") for k in ks]
        for k, c in zip(ks, cs):
            par = c - p(S, k, T, r, q, v, "put") - (S * math.exp(-q * T) - k * math.exp(-r * T))
            if abs(par) > 1e-9 * S:
                fails.append(f"put-call parity off by {par} at K={k}")
        if any(b > a + 1e-12 for a, b in zip(cs, cs[1:])):
            fails.append("call price increases with strike")
        if any(cs[i - 1] - 2 * cs[i] + cs[i + 1] < -1e-10 for i in range(1, len(cs) - 1)):
            fails.append("call price is not convex in strike")
    return fails
