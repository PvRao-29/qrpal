"""Independent oracle for the median/mean efficiency: every ingredient is computed numerically from the density.

Student t: neither Gamma nor the variance formula is used. The normalising constant C = integral of
(1 + t^2 / nu)^(-(nu + 1) / 2) dt and the second moment are integrated with the trapezoid rule after the substitution
t = sinh(u) (which handles both the Gaussian core and the polynomial tails; the trapezoid rule converges
geometrically for such smooth decaying integrands). Then f(0) = 1 / C and sigma^2 = (integral of t^2 ...) / C.

Contaminated normal: the median is located by bisection on the CDF (built from erfc), the density there is the
Richardson-extrapolated central difference of the CDF, and the variance is integrated numerically (again with
t = sinh(u), which copes with the two scales 1 and k). Then ARE = 4 f(m)^2 sigma^2, with the 1 / (4 f^2) law for
the median taken as given.

Break-even: scan eps on a grid with the oracle's own ARE, then bisect the first crossing of 1. No cubic is solved.

check() tests the 1 / (4 n f^2) law itself: n Var(sample median) for n = 2001, computed by numerically integrating
the exact density of the middle order statistic, must be within 0.5% of the asymptotic value."""
import math


def _trap_sinh(g, umax, h=0.004):
    """integral over the real line of g(t) dt with t = sinh(u), trapezoid rule on [-umax, umax]."""
    m = int(umax / h)
    vals = [g(math.sinh(i * h)) * math.cosh(i * h) for i in range(-m, m + 1)]
    return h * math.fsum(vals)


def are_student_t(nu):
    if nu <= 2:
        return None
    dens = lambda t: math.exp(-(nu + 1) / 2 * math.log1p(t * t / nu))
    # tails decay like |t|^-(nu - 1) in the second moment, i.e. e^(-(nu - 2) u): go far enough for e^-60
    umax = min(650.0, 60.0 / (min(nu, 4.0) - 2) + 8.0)
    c = _trap_sinh(dens, umax)
    m2 = _trap_sinh(lambda t: t * t * dens(t), umax)
    f0 = 1 / c
    return 4 * f0 * f0 * (m2 / c)


def _mix_cdf(x, eps, k):
    return (1 - eps) * 0.5 * math.erfc(-x / math.sqrt(2)) + eps * 0.5 * math.erfc(-x / (k * math.sqrt(2)))


def are_contaminated(eps, k):
    lo, hi = -10.0 * max(1, k), 10.0 * max(1, k)
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if _mix_cdf(mid, eps, k) < 0.5:
            lo = mid
        else:
            hi = mid
    m = 0.5 * (lo + hi)
    s = min(1.0, k) * 1e-2
    d = lambda h: (_mix_cdf(m + h, eps, k) - _mix_cdf(m - h, eps, k)) / (2 * h)
    d1, d2, d3 = d(s), d(s / 2), d(s / 4)
    r1, r2 = (4 * d2 - d1) / 3, (4 * d3 - d2) / 3
    f = (16 * r2 - r1) / 15
    dens = lambda t: ((1 - eps) * math.exp(-t * t / 2) + eps / k * math.exp(-t * t / (2 * k * k))) / math.sqrt(2 * math.pi)
    umax = math.asinh(40 * max(1.0, k))
    var = _trap_sinh(lambda t: (t - m) ** 2 * dens(t), umax, h=0.002)
    return 4 * f * f * var


def breakeven_contamination(k):
    if k == 1:
        return None
    grid = [i / 4000 for i in range(1, 4000)]
    prev = None
    for e in grid:
        if are_contaminated(e, k) >= 1:
            lo, hi = (prev if prev is not None else 0.0), e
            for _ in range(60):
                mid = 0.5 * (lo + hi)
                if are_contaminated(mid, k) >= 1:
                    hi = mid
                else:
                    lo = mid
            return hi
        prev = e
    return None


def _n_var_median(n, dens, cdf, lo, hi, steps=20000):
    """n Var(X_(m+1)) for n = 2m + 1, by Simpson's rule on the exact order-statistic density."""
    m = (n - 1) // 2
    logc = math.lgamma(n + 1) - 2 * math.lgamma(m + 1)
    h = (hi - lo) / steps
    s0 = s2 = 0.0
    for i in range(steps + 1):
        x = lo + i * h
        F = cdf(x)
        if F <= 0 or F >= 1:
            continue
        w = 1 if i in (0, steps) else (4 if i % 2 else 2)
        g = w * math.exp(logc + m * math.log(F) + m * math.log1p(-F)) * dens(x)
        s0 += g
        s2 += g * x * x
    return n * (s2 / s0)


def check(ref):
    fails = []
    n = 2001
    for eps, k in ((0.0, 1.0), (0.1, 3.0), (0.3, 5.0)):
        dens = lambda t: ((1 - eps) * math.exp(-t * t / 2) + eps / k * math.exp(-t * t / (2 * k * k))) / math.sqrt(2 * math.pi)
        cdf = lambda x: _mix_cdf(x, eps, k)
        var = (1 - eps) + eps * k * k
        nv = _n_var_median(n, dens, cdf, -1.0, 1.0)
        got = ref["are_contaminated"](eps, k) if eps else ref["are_contaminated"](0.0, 2.0)
        if abs(var / nv - got) > 5e-3 * got:
            fails.append(f"finite-sample median efficiency {var / nv} at n = {n} is far from the asymptotic {got} (eps={eps}, k={k})")
    return fails
