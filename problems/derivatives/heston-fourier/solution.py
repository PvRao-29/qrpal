"""Heston call prices by Fourier inversion, with the branch-safe characteristic function.

Characteristic function of x_T = ln S_T (the "little trap" form, which never crosses the branch cut of the
complex logarithm because |g e^{-dT}| < 1 along the integration path):
    b = kappa - rho sigma i u,   d = sqrt(b^2 + sigma^2 (u^2 + i u))   (principal root, Re d >= 0),
    g = (b - d)/(b + d),
    C = (kappa theta / sigma^2) [ (b - d) T - 2 log((1 - g e^{-dT})/(1 - g)) ],
    D = ((b - d)/sigma^2) (1 - e^{-dT})/(1 - g e^{-dT}),
    phi(u) = exp(i u (ln S + (r - q) T) + C + D v0).
Price (Gil-Pelaez / Heston): C = S e^{-qT} P1 - K e^{-rT} P2 with
    P2 = 1/2 + (1/pi) int_0^inf Re[e^{-iu ln K} phi(u) / (iu)] du,
    P1 = 1/2 + (1/pi) int_0^inf Re[e^{-iu ln K} phi(u - i) / (iu phi(-i))] du,   phi(-i) = S e^{(r-q)T}.
For small sigma, b - d is computed as -sigma^2 (u^2 + iu)/(b + d) and the logarithm of 1 + z, z = g(1 - e^{-dT})/(1 - g)
(which is O(sigma^2)), as 2 atanh(z/(2 + z)), so nothing is divided by sigma^2 after a cancellation.
Both integrals are summed together (one integrand) by 20-point Gauss-Legendre on panels of width
w = 2 / sqrt(v_bar T) (v_bar the larger of v0 and theta), each panel refined adaptively (halved until the halves
agree with the whole), continuing until three consecutive panels each contribute less than 1e-15 of the price
scale. The integrand is bounded at 0 (its limit exists) and decays exponentially; for long maturities and a large
vol of vol the characteristic function has singularities close to the real axis, which is why fixed panels are
not enough.
Put by parity: P = C - S e^{-qT} + K e^{-rT}.

Time O(panels * 20) evaluations of the characteristic function, space O(recursion depth).
"""
import cmath
import math


def _gauss_legendre(n):
    nodes, weights = [], []
    for k in range(1, n + 1):
        x = math.cos(math.pi * (k - 0.25) / (n + 0.5))
        for _ in range(100):
            p0, p1 = 1.0, x
            for j in range(2, n + 1):
                p0, p1 = p1, ((2 * j - 1) * x * p1 - (j - 1) * p0) / j
            dp = n * (x * p1 - p0) / (x * x - 1)
            dx = p1 / dp
            x -= dx
            if abs(dx) < 1e-16:
                break
        nodes.append(x)
        weights.append(2 / ((1 - x * x) * dp * dp))
    return nodes, weights


_GL = _gauss_legendre(20)


def _cf(u, S, T, r, q, v0, kappa, theta, sigma, rho):
    iu = 1j * u
    b = kappa - rho * sigma * iu
    d = cmath.sqrt(b * b + sigma * sigma * (u * u + iu))
    # b - d = (b^2 - d^2)/(b + d) = -sigma^2 (u^2 + iu)/(b + d): no cancellation when sigma is small
    bd = -(u * u + iu) / (b + d)                       # (b - d) / sigma^2
    g = bd * sigma * sigma / (b + d)
    e = cmath.exp(-d * T)
    z = g * (1 - e) / (1 - g)                          # (1 - g e)/(1 - g) = 1 + z
    log1pz = 2 * cmath.atanh(z / (2 + z)) if abs(z) < 0.5 else cmath.log(1 + z)
    C = kappa * theta * (bd * T - 2 * log1pz / sigma ** 2)
    D = bd * (1 - e) / (1 - g * e)
    return cmath.exp(iu * (math.log(S) + (r - q) * T) + C + D * v0)


def heston_cf(u, S, T, r, q, v0, kappa, theta, sigma, rho):
    z = _cf(u, S, T, r, q, v0, kappa, theta, sigma, rho)
    return [z.real, z.imag]


def heston_call(S, K, T, r, q, v0, kappa, theta, sigma, rho):
    args = (S, T, r, q, v0, kappa, theta, sigma, rho)
    lnK = math.log(K)
    fwd = S * math.exp((r - q) * T)
    a1, a2 = S * math.exp(-q * T), K * math.exp(-r * T)

    def f(u):
        # S e^{-qT} * integrand(P1) - K e^{-rT} * integrand(P2)
        w = cmath.exp(-1j * u * lnK) / (1j * u)
        return (a1 * w * _cf(u - 1j, *args) / fwd - a2 * w * _cf(u, *args)).real

    xs, ws = _GL
    scale = 1e-15 * (a1 + a2)

    def gl(lo, hi):
        mid, half = (lo + hi) / 2, (hi - lo) / 2
        return half * sum(wk * f(mid + half * xk) for xk, wk in zip(xs, ws))

    def adaptive(lo, hi, whole, depth):
        # the characteristic function can have singularities close to the real axis (moment explosion), so a
        # panel is accepted only when splitting it in two does not change its value
        mid = (lo + hi) / 2
        left, right = gl(lo, mid), gl(mid, hi)
        if abs(left + right - whole) <= scale or depth >= 20:
            return left + right
        return adaptive(lo, mid, left, depth + 1) + adaptive(mid, hi, right, depth + 1)

    width = 2.0 / math.sqrt(max(v0, theta) * T)
    total, lo, quiet = 0.0, 0.0, 0
    while quiet < 3 and lo < 1e5:
        panel = adaptive(lo, lo + width, gl(lo, lo + width), 0)
        total += panel
        quiet = quiet + 1 if abs(panel) < scale else 0
        lo += width
    return 0.5 * (a1 - a2) + total / math.pi


def heston_put(S, K, T, r, q, v0, kappa, theta, sigma, rho):
    return heston_call(S, K, T, r, q, v0, kappa, theta, sigma, rho) - S * math.exp(-q * T) + K * math.exp(-r * T)
