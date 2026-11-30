"""Independent oracle for the discrete hedging error, in 40-digit decimals.

hedge_error: the error is accumulated step by step as -sum_i [V(t_{i+1}, S_{i+1}) - V(t_i, S_i) - D_i (S_{i+1} - S_i)]
(the telescoping form), not as premium plus gains minus payoff.
hedge_error_sd: no moment formulas and no assumption that the step errors are uncorrelated. With R = S_{i+1}/S_i
and g(R) = R^2 - 2aR + a, the conditional mean and second moment of the remaining error are d_k s^2 and c_k s^4;
they satisfy the backward recursions
    d_k = e^{sigma^2 tau_{k+1}} E[g] + d_{k+1} E[R^2],
    c_k = e^{2 sigma^2 tau_{k+1}} E[g^2] + 2 e^{sigma^2 tau_{k+1}} d_{k+1} E[g R^2] + c_{k+1} E[R^4],
and Var H = c_0 S_0^4 - (d_0 S_0^2)^2. The five one-step expectations are computed by double-exponential
quadrature against the lognormal density of R. Rescaled by the time factors (u_k = d_k e^{-sigma^2 tau_k},
v_k = c_k e^{-2 sigma^2 tau_k}) the recursion is one fixed affine map, applied N times by repeated squaring of its
3x3 matrix, so N = 10^7 costs 24 squarings.
steps_needed: bisection over N on the oracle's own standard deviation. check() tests that the reference's sd is
decreasing in N and that sd * sqrt(N) converges."""
# ---- decimal double-exponential quadrature and normal cdf (oracle toolkit) ----
import math
from decimal import Decimal, Context, localcontext

CTX = Context(prec=50, Emin=-10 ** 6, Emax=10 ** 6)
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


def hedge_error(path, sigma, T):
    with localcontext(CTX):
        P = [Decimal(x) for x in path]
        s2, T = Decimal(sigma) ** 2, Decimal(T)
        n = len(P) - 1
        dt = T / n
        V = lambda t, s: s * s * (s2 * (T - t)).exp()
        D = lambda t, s: 2 * s * (s2 * (T - t)).exp()
        tot = Decimal(0)
        for i in range(n):
            tot -= V((i + 1) * dt, P[i + 1]) - V(i * dt, P[i]) - D(i * dt, P[i]) * (P[i + 1] - P[i])
        return float(tot)


def _sd(S0, sigma, T, N, cache={}):
    key = (S0, sigma, T, N)
    if key in cache:
        return cache[key]
    sig, T = Decimal(sigma), Decimal(T)
    s2 = sig * sig
    dt = T / N
    a = (s2 * dt).exp()
    E = lambda f: lognormal_expect(f, [], Decimal(1), dt, Decimal(0), sig)
    g = lambda R: R * R - 2 * a * R + a
    Eg, Eg2, EgR2 = E(g), E(lambda R: g(R) ** 2), E(lambda R: g(R) * R * R)
    ER2, ER4 = E(lambda R: R * R), E(lambda R: R ** 4)
    # (1, u_{k+1}, v_{k+1}) -> (1, u_k, v_k)
    M = [[Decimal(1), Decimal(0), Decimal(0)],
         [Eg / a, ER2 / a, Decimal(0)],
         [Eg2 / (a * a), 2 * EgR2 / (a * a), ER4 / (a * a)]]
    mul = lambda A, B: [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    P = [[Decimal(int(i == j)) for j in range(3)] for i in range(3)]
    n = N
    while n:
        if n & 1:
            P = mul(P, M)
        M = mul(M, M)
        n >>= 1
    u0, v0 = P[1][0], P[2][0]
    d, c = u0 * (s2 * T).exp(), v0 * (2 * s2 * T).exp()
    S0 = Decimal(S0)
    cache[key] = (c * S0 ** 4 - (d * S0 * S0) ** 2).sqrt()
    return cache[key]


def hedge_error_sd(S0, sigma, T, N):
    with localcontext(CTX):
        return float(_sd(S0, sigma, T, N))


def steps_needed(S0, sigma, T, target):
    with localcontext(CTX):
        tg = Decimal(target)
        lo, hi = 0, 8192                      # sd(hi) <= target for every test (answers are at most 5000)
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if _sd(S0, sigma, T, mid) > tg:
                lo = mid
            else:
                hi = mid
        return hi


def check(ref):
    fails = []
    sd = ref["hedge_error_sd"]
    for S0, v, T in ((100, 0.2, 1), (10, 0.8, 3), (500, 0.02, 0.1)):
        prev = None
        for N in (1, 2, 3, 5, 10, 50, 300, 2000, 10 ** 5, 10 ** 7):
            x = sd(S0, v, T, N)
            if prev is not None and x >= prev:
                fails.append(f"sd not decreasing in N at N={N}")
            prev = x
        a, b = sd(S0, v, T, 10 ** 6) * 1e3, sd(S0, v, T, 10 ** 7) * math.sqrt(1e7)
        if abs(a - b) > 1e-4 * b:
            fails.append("sd * sqrt(N) does not settle")
    return fails
