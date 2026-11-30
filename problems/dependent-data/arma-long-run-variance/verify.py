"""Independent oracle for the ARMA long-run variance problem.

- Autocovariances: the two moment equations g0 = phi g1 + s2 (1 + theta (phi + theta)), g1 = phi g0 + theta s2
  solved as a 2 x 2 linear system by Cramer's rule in exact fractions (not the closed form), then g_k = phi^(k-1) g1
  for k >= 1, exactly.
- Long-run variance (ARMA(1,1)): g0 + 2 g1 / (1 - phi), the geometric tail of those exact autocovariances.
- Spectral density: (1 / 2 pi) [g0 + 2 sum_k g_k cos(k w)], the autocovariance series summed with math.fsum
  until the terms are negligible, when |phi| <= 0.99; closer to the unit circle the transfer function
  |1 + theta e^{-iw}|^2 / |1 - phi e^{-iw}|^2 in 60-digit decimals with cos from its Taylor series.
- General ARMA(p, q): stationarity from the roots of 1 - phi_1 z - ... - phi_p z^p (Durand-Kerner iteration,
  complex arithmetic), and the long-run variance as sigma^2 (sum_j psi_j)^2 with the MA(infinity) weights
  psi_j = theta_j + sum_i phi_i psi_{j-i} summed until they die out.
check(): LRV = 2 pi f(0) and LRV = g0 + 2 sum g_k numerically; white noise when theta = -phi."""
import cmath
import math
from decimal import Decimal, localcontext
from fractions import Fraction


def _gammas(phi, theta, sigma):
    p, t, s2 = Fraction(phi), Fraction(theta), Fraction(sigma) ** 2
    # [1, -p; -p, 1] [g0; g1] = [s2 (1 + t (p + t)); t s2]
    a11, a12, a21, a22 = Fraction(1), -p, -p, Fraction(1)
    b1, b2 = s2 * (1 + t * (p + t)), t * s2
    det = a11 * a22 - a12 * a21
    return (b1 * a22 - a12 * b2) / det, (a11 * b2 - a21 * b1) / det


def arma11_autocov(phi, theta, sigma, lag):
    if abs(phi) >= 1:
        return None
    g0, g1 = _gammas(phi, theta, sigma)
    if lag == 0:
        return float(g0)
    return float(g1 * Fraction(phi) ** (lag - 1))


def arma11_long_run_variance(phi, theta, sigma):
    if abs(phi) >= 1:
        return None
    g0, g1 = _gammas(phi, theta, sigma)
    return float(g0 + 2 * g1 / (1 - Fraction(phi)))


def _dcos(x):
    with localcontext() as c:
        c.prec += 10
        x2, term, total, k = x * x, Decimal(1), Decimal(1), 0
        while True:
            k += 2
            term = -term * x2 / (k * (k - 1))
            if abs(term) < Decimal(10) ** -75:
                break
            total += term
    return total


def arma11_spectral_density(phi, theta, sigma, omega):
    if abs(phi) >= 1:
        return None
    if abs(phi) <= 0.99:
        g0, g1 = _gammas(phi, theta, sigma)
        g0, g1 = float(g0), float(g1)
        terms, k, gk = [g0], 1, g1
        while k < 20000:
            terms.append(2 * gk * math.cos(k * omega))
            if abs(gk) < 1e-22 * abs(g0) and k > 5:
                break
            gk *= phi
            k += 1
        return math.fsum(terms) / (2 * math.pi)
    with localcontext() as c:
        c.prec = 60
        cw = _dcos(Decimal(omega))
        p, t, s = Decimal(phi), Decimal(theta), Decimal(sigma)
        num = 1 + 2 * t * cw + t * t
        den = 1 - 2 * p * cw + p * p
        pi = Decimal("3.14159265358979323846264338327950288419716939937510582097494")
        return float(s * s * num / (2 * pi * den))


def _roots(coefs):
    """Roots of c_0 + c_1 z + ... + c_p z^p (c_p != 0) by Durand-Kerner."""
    p = len(coefs) - 1
    lead = coefs[-1]
    a = [c / lead for c in coefs]
    z = [(0.4 + 0.9j) ** k for k in range(p)]
    f = lambda x: sum(a[k] * x ** k for k in range(p + 1))
    for _ in range(2000):
        new = []
        for i in range(p):
            den = 1
            for j in range(p):
                if j != i:
                    den *= z[i] - z[j]
            new.append(z[i] - f(z[i]) / den)
        if max(abs(x - y) for x, y in zip(new, z)) < 1e-15:
            z = new
            break
        z = new
    return z


def arma_long_run_variance(phis, thetas, sigma):
    while phis and phis[-1] == 0:
        phis = phis[:-1]
    if phis:
        roots = _roots([1.0] + [-x for x in phis])
        if min(abs(r) for r in roots) <= 1 + 1e-9:
            return None
    psi, total = [1.0], [1.0]
    for j in range(1, 100000):
        v = (thetas[j - 1] if j <= len(thetas) else 0.0) + sum(phis[i - 1] * psi[j - i] for i in range(1, len(phis) + 1) if j - i >= 0)
        psi.append(v)
        total.append(v)
        if j > len(thetas) + len(phis) + 5 and max(abs(x) for x in psi[-len(phis) - 1:]) < 1e-20:
            break
    return sigma * sigma * math.fsum(total) ** 2


def check(ref):
    fails = []
    for phi, theta in ((0.5, 0.3), (-0.7, 0.9), (0.95, -0.5), (0.2, -1.0), (0.0, 2.0)):
        lrv = ref["arma11_long_run_variance"](phi, theta, 1.3)
        f0 = ref["arma11_spectral_density"](phi, theta, 1.3, 0.0)
        if not math.isclose(lrv, 2 * math.pi * f0, rel_tol=1e-12, abs_tol=1e-15):
            fails.append(f"LRV != 2 pi f(0) at phi={phi}, theta={theta}")
        gs = [ref["arma11_autocov"](phi, theta, 1.3, k) for k in range(3000)]
        if not math.isclose(lrv, gs[0] + 2 * math.fsum(gs[1:]), rel_tol=1e-9, abs_tol=1e-12):
            fails.append(f"LRV != sum of autocovariances at phi={phi}, theta={theta}")
    for phi in (-0.9, 0.4, 0.99):
        if not math.isclose(ref["arma11_autocov"](phi, -phi, 2.0, 0), 4.0, rel_tol=1e-12) or ref["arma11_autocov"](phi, -phi, 2.0, 3) != 0:
            fails.append(f"theta = -phi should be white noise (phi = {phi})")
    return fails
