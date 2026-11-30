"""Long-run variance of an ARMA(1,1), its spectral density, and the general ARMA(p, q) case.

x_t = phi x_{t-1} + e_t + theta e_{t-1}, Var(e) = sigma^2, |phi| < 1.

Autocovariances. Multiply by x_t and by x_{t-1} and take expectations, using E[x_t e_t] = sigma^2 and
E[x_t e_{t-1}] = (phi + theta) sigma^2:
    g0 = phi g1 + sigma^2 (1 + theta (phi + theta)),     g1 = phi g0 + theta sigma^2,
so g0 = sigma^2 (1 + 2 phi theta + theta^2)/(1 - phi^2), g1 = sigma^2 (1 + phi theta)(phi + theta)/(1 - phi^2), and
g_k = phi^(k-1) g1 for k >= 1 (beyond lag 1 only the AR part acts).

Long-run variance sum_k g_k = 2 pi f(0). With the lag operator, x = (1 + theta L)/(1 - phi L) e, and the spectral
density is f(w) = sigma^2 |1 + theta e^{-iw}|^2 / (2 pi |1 - phi e^{-iw}|^2). At w = 0: sigma^2 (1 + theta)^2/(1 - phi)^2.
In general, sigma^2 (1 + sum theta)^2 / (1 - sum phi)^2: the AR and MA polynomials evaluated at z = 1.

Numerics of f(w): 1 - 2 phi cos w + phi^2 cancels near (phi, w) = (1, 0) and (-1, pi). Write it as
(1 - phi)^2 + 4 phi sin^2(w/2) for phi >= 0 and (1 + phi)^2 - 4 phi cos^2(w/2) for phi < 0: two non-negative
terms either way. The same for the MA factor with theta -> -theta.

Stationarity of a general AR polynomial: the step-down (inverse Levinson / Schur-Cohn) recursion. With
kappa = phi_p, the order p-1 coefficients are (phi_j + kappa phi_{p-j}) / (1 - kappa^2); the polynomial is
stationary iff every kappa met on the way down has |kappa| < 1.

Time O(1) for the ARMA(1,1) functions, O(p^2) for the general check. Space O(p).
"""
import math


def arma11_autocov(phi, theta, sigma, lag):
    if abs(phi) >= 1:
        return None
    s2 = sigma * sigma
    d = (1.0 - phi) * (1.0 + phi)
    if lag == 0:
        return s2 * (1.0 + 2.0 * phi * theta + theta * theta) / d
    g1 = s2 * (1.0 + phi * theta) * (phi + theta) / d
    return g1 * phi ** (lag - 1)


def arma11_long_run_variance(phi, theta, sigma):
    if abs(phi) >= 1:
        return None
    return (sigma * (1.0 + theta) / (1.0 - phi)) ** 2


def _abs2(c, w):
    """|1 - c e^{-iw}|^2 = 1 - 2 c cos w + c^2, as a sum of two non-negative terms."""
    if c >= 0:
        return (1.0 - c) ** 2 + 4.0 * c * math.sin(w / 2) ** 2
    return (1.0 + c) ** 2 - 4.0 * c * math.cos(w / 2) ** 2


def arma11_spectral_density(phi, theta, sigma, omega):
    if abs(phi) >= 1:
        return None
    return sigma * sigma * _abs2(-theta, omega) / (2.0 * math.pi * _abs2(phi, omega))


def _stationary(phis):
    a = list(phis)
    while a:
        k = a[-1]
        if abs(k) >= 1:
            return False
        p = len(a)
        a = [(a[j] + k * a[p - 2 - j]) / (1.0 - k * k) for j in range(p - 1)]
    return True


def arma_long_run_variance(phis, thetas, sigma):
    if not _stationary(phis):
        return None
    return (sigma * (1.0 + math.fsum(thetas)) / (1.0 - math.fsum(phis))) ** 2
