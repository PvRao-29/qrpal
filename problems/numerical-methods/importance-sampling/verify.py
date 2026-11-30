"""Independent oracle for importance-sampling: no closed form for the second moment.

- is_estimate: the definition in 50-digit decimals (weights exp(-theta x + theta^2/2) from Decimal.exp).
- is_relative_variance: both p = P(Z > c) and the second moment E_theta[1{X > c} w(X)^2] are computed by composite
  20-point Gauss-Legendre quadrature of their defining integrals in 40-digit decimals,
      p = int_c^inf phi(x) dx,    M2 = int_c^inf w(x)^2 phi(x - theta) dx,
  with the integrand written exactly as the definition (weight squared times the proposal density), truncated
  where the integrand has fallen below 1e-40 of its value at c; then r = M2 / p^2 - 1.
- optimal_theta: golden-section search on log M2(theta) (p does not depend on theta) in 50-digit decimals, with
  Q evaluated by its continued fraction (Lentz) or Taylor series, never through the inverse Mills ratio.
"""
from decimal import Decimal as D, localcontext

PI = D("3.14159265358979323846264338327950288419716939937510582097494459")


def is_estimate(c, theta, zs):
    with localcontext() as ctx:
        ctx.prec = 50
        C, T = D(c), D(theta)
        total = D(0)
        for z in zs:
            x = T + D(z)
            if x > C:
                total += (-T * x + T * T / 2).exp()
        return float(total / len(zs))


def _gl20():
    """20-point Gauss-Legendre nodes and weights on [-1, 1] in decimals (Newton on the Legendre recurrence)."""
    import math
    n, nodes, weights = 20, [], []
    for i in range(n):
        x = D(math.cos(math.pi * (i + 0.75) / (n + 0.5)))
        for _ in range(60):
            p0, p1 = D(1), x
            for k in range(1, n):
                p0, p1 = p1, ((2 * k + 1) * x * p1 - k * p0) / (k + 1)
            dp = n * (p0 - x * p1) / (1 - x * x)
            dx = p1 / dp
            x -= dx
            if abs(dx) < D("1e-35"):
                break
        p0, p1 = D(1), x
        for k in range(1, n):
            p0, p1 = p1, ((2 * k + 1) * x * p1 - k * p0) / (k + 1)
        dp = n * (p0 - x * p1) / (1 - x * x)
        nodes.append(x)
        weights.append(2 / ((1 - x * x) * dp * dp))
    return nodes, weights


def _integral(f, a, b, panels):
    """Composite 20-point Gauss-Legendre on [a, b]."""
    xs, ws = _gl20()
    h = (b - a) / panels
    total = D(0)
    for k in range(panels):
        mid, half = a + (k + D("0.5")) * h, h / 2
        total += half * sum(w * f(mid + half * x) for x, w in zip(xs, ws))
    return total


def is_relative_variance(c, theta):
    with localcontext() as ctx:
        ctx.prec = 40
        C, T = D(c), D(theta)
        root = (2 * PI).sqrt()
        phi = lambda x: (-(x * x) / 2).exp() / root
        # both integrands decay like exp(-k t - t^2 / 2) beyond c, with k = c (for p) or c + theta (for M2):
        # integrate over a length where they fall by e^-95, in panels of width at most 1 / (k + 1)
        def tail(f, k):
            L = min(D(95) / (k + 1), D(14))
            return _integral(f, C, C + L, int(L * (k + 1)) + 4)
        p = tail(phi, C)
        m2 = tail(lambda x: ((-T * x + T * T / 2).exp()) ** 2 * phi(x - T), C + T)
        return float(m2 / (p * p) - 1)


def _log_q(x):
    """log P(Z > x) in decimals: Taylor series of erf for small arguments, a continued fraction otherwise."""
    t = x / D(2).sqrt()
    if t < 3:
        total, term, n = D(0), t, 0
        while True:
            add = term / (2 * n + 1)
            total += add
            if abs(add) < D("1e-60"):
                break
            n += 1
            term = -term * t * t / n
        erf = 2 / PI.sqrt() * total
        return ((1 - erf) / 2).ln()
    tiny = D("1e-200")
    f, C, Dd, k = t, t, D(0), 1
    while True:
        a = D(k) / 2
        Dd = t + a * Dd
        Dd = tiny if Dd == 0 else Dd
        C = t + a / C
        C = tiny if C == 0 else C
        Dd = 1 / Dd
        delta = C * Dd
        f *= delta
        if abs(delta - 1) < D("1e-45"):
            break
        k += 1
    return (-(t * t)).exp().ln() - PI.sqrt().ln() - f.ln() - D(2).ln()


def optimal_theta(c):
    with localcontext() as ctx:
        ctx.prec = 50
        C = D(c)
        g = (D(5).sqrt() - 1) / 2
        F = lambda th: th * th + _log_q(C + th)
        a, b = D(0), C + 2
        x1, x2 = b - g * (b - a), a + g * (b - a)
        f1, f2 = F(x1), F(x2)
        while b - a > D("1e-22"):
            if f1 < f2:
                b, x2, f2 = x2, x1, f1
                x1 = b - g * (b - a)
                f1 = F(x1)
            else:
                a, x1, f1 = x1, x2, f2
                x2 = a + g * (b - a)
                f2 = F(x2)
        return float((a + b) / 2)
