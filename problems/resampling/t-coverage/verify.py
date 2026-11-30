"""Independent oracle for the t-interval coverage, by numerical integration.

With t = sqrt(nu) tan(u), the t density becomes proportional to cos(u)^(nu - 1) on (-pi/2, pi/2), so
    P(|T_nu| <= z) = int_0^theta cos^(nu-1) / int_0^(pi/2) cos^(nu-1),   theta = atan(z / sqrt(nu)).
Both integrals are computed by composite Gauss-Legendre quadrature (20 nodes per panel, nodes found by Newton's
method on the Legendre polynomial), so no gamma function, no closed-form series and no normalising constant is
used: the normalisation is itself an integral. For large nu the integrand is negligible beyond the point where
(nu - 1) log cos u < -750, so the integration stops there. Quantiles and the smallest n are found by bisection on
this integral. check() tests that the reference's coverage increases with n and tends to 2 Phi(z) - 1."""
import math


def _gl_nodes(m):
    xs, ws = [], []
    for i in range(1, m + 1):
        x = math.cos(math.pi * (i - 0.25) / (m + 0.5))
        for _ in range(100):
            p0, p1 = 1.0, x
            for k in range(2, m + 1):
                p0, p1 = p1, ((2 * k - 1) * x * p1 - (k - 1) * p0) / k
            dp = m * (x * p1 - p0) / (x * x - 1)
            dx = p1 / dp
            x -= dx
            if abs(dx) < 1e-16:
                break
        xs.append(x)
        ws.append(2 / ((1 - x * x) * dp * dp))
    return xs, ws


GX, GW = _gl_nodes(20)


def _integral(f, a, b, panels):
    if b <= a:
        return 0.0
    h = (b - a) / panels
    tot = 0.0
    for p in range(panels):
        c = a + (p + 0.5) * h
        tot += sum(w * f(c + 0.5 * h * x) for x, w in zip(GX, GW))
    return tot * h / 2


def _coverage(z, nu):
    f = (lambda u: 1.0) if nu == 1 else (lambda u: math.exp((nu - 1) * math.log(math.cos(u))))
    top = math.pi / 2 if nu <= 1 else min(math.pi / 2, math.acos(math.exp(-750 / (nu - 1))) if nu > 2 else math.pi / 2)
    theta = math.atan2(z, math.sqrt(nu))
    a = min(theta, top)
    inside = _integral(f, 0.0, a, 60)
    outside = _integral(f, a, top, 60)
    return inside / (inside + outside)


def normal_interval_coverage(n, z):
    if n < 2:
        return None
    return _coverage(z, n - 1)


def t_critical(n, level):
    if n < 2:
        return None
    lo, hi = 0.0, 1.0
    while _coverage(hi, n - 1) < level:
        lo, hi = hi, hi * 2
    for _ in range(200):
        mid = (lo + hi) / 2
        if mid in (lo, hi):
            break
        if _coverage(mid, n - 1) < level:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def min_n_for_coverage(z, target):
    if target >= math.erf(z / math.sqrt(2)):
        return None
    n = 2
    while _coverage(z, n - 1) < target:
        n *= 2
    lo = max(1, n // 2)
    while n - lo > 1:
        mid = (lo + n) // 2
        if _coverage(z, mid - 1) >= target:
            n = mid
        else:
            lo = mid
    return n if n == 2 or _coverage(z, n - 2) < target else n - 1


def check(ref):
    fails = []
    for z in (0.3, 1.0, 1.645, 1.96, 3.0):
        prev = 0.0
        for n in list(range(2, 40)) + [100, 1000, 10000, 100000]:
            c = ref["normal_interval_coverage"](n, z)
            if c <= prev:
                fails.append(f"coverage does not increase with n at z = {z}, n = {n}")
                break
            prev = c
        lim = math.erf(z / math.sqrt(2))
        if not (lim - 1e-4 < prev < lim):
            fails.append(f"coverage at n = 1e5 is {prev}, the limit 2 Phi(z) - 1 is {lim} (z = {z})")
    return fails
