"""Maximum likelihood for an Ornstein-Uhlenbeck process observed every dt, using the exact transition density.

dX = kappa (mu - X) dt + sigma dW. Given X_{t-1}, X_t is normal with
    mean  mu + (X_{t-1} - mu) phi,   phi = exp(-kappa dt),
    var   v = sigma^2 (1 - phi^2) / (2 kappa).
Conditional on x_0 the log-likelihood is a Gaussian AR(1) likelihood in (c, phi, v) with c = mu (1 - phi):
    l = -(m/2) log(2 pi v) - sum (x_t - c - phi x_{t-1})^2 / (2 v),     m = n - 1.
For any v it is maximised over (c, phi) by OLS of x_t on (1, x_{t-1}); then v_hat = RSS / m (divisor m, not m - 2).
The map (mu, kappa, sigma) <-> (c, phi, v) is one-to-one for 0 < phi < 1, so by invariance
    kappa = -ln(phi)/dt,  mu = c / (1 - phi),  sigma^2 = 2 kappa v / (1 - phi^2).
With mu known, the regression has no intercept: phi_hat = sum (x_{t-1} - mu)(x_t - mu) / sum (x_{t-1} - mu)^2.
(An Euler discretisation would instead read kappa ~ (1 - phi)/dt and sigma^2 ~ v/dt: biased whenever kappa dt is
not small.)

Time O(n), space O(n).
"""
import math


def _ols(u, v):
    m = len(u)
    ub, vb = math.fsum(u) / m, math.fsum(v) / m
    suu = math.fsum((a - ub) ** 2 for a in u)
    if suu == 0:
        return None
    phi = math.fsum((a - ub) * (b - vb) for a, b in zip(u, v)) / suu
    return vb - phi * ub, phi


def _to_ou(phi, rss, m, dt):
    if not 0 < phi < 1 or rss <= 0:
        return None
    v = rss / m
    kappa = -math.log(phi) / dt
    return kappa, math.sqrt(2 * kappa * v / ((1 - phi) * (1 + phi)))


def ou_mle(xs, dt):
    if len(xs) < 3:
        return None
    u, w = xs[:-1], xs[1:]
    f = _ols(u, w)
    if f is None:
        return None
    c, phi = f
    rss = math.fsum((b - c - phi * a) ** 2 for a, b in zip(u, w))
    o = _to_ou(phi, rss, len(u), dt)
    if o is None:
        return None
    return [c / (1 - phi), o[0], o[1]]


def ou_loglik(xs, dt, mu, kappa, sigma):
    phi = math.exp(-kappa * dt)
    v = sigma * sigma * -math.expm1(-2 * kappa * dt) / (2 * kappa)
    m = len(xs) - 1
    ss = math.fsum((b - mu - (a - mu) * phi) ** 2 for a, b in zip(xs[:-1], xs[1:]))
    return -0.5 * m * math.log(2 * math.pi * v) - ss / (2 * v)


def ou_mle_known_mean(xs, dt, mu):
    if len(xs) < 2:
        return None
    u = [a - mu for a in xs[:-1]]
    w = [b - mu for b in xs[1:]]
    suu = math.fsum(a * a for a in u)
    if suu == 0:
        return None
    phi = math.fsum(a * b for a, b in zip(u, w)) / suu
    rss = math.fsum((b - phi * a) ** 2 for a, b in zip(u, w))
    o = _to_ou(phi, rss, len(u), dt)
    return None if o is None else [o[0], o[1]]
