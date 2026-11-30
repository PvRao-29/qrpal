"""Independent oracle for OU maximum likelihood: numerical maximisation instead of the closed form.

In 40-digit decimal arithmetic. For a trial phi the intercept and the variance are profiled out (c = mean(x_t) -
phi mean(x_{t-1}), v = RSS / m), and the profile likelihood, i.e. RSS(phi), is minimised over 0 < phi < 1 by golden-
section search to 1e-24; an optimum at the edge of (0, 1) means no OU fit (None), and so does an RSS that is zero to 20 digits. The map from the one-step variance
v to sigma uses the transition variance as an integral, v = sigma^2 * integral_0^dt exp(-2 kappa s) ds, evaluated by
Simpson's rule (2000 panels), not by its closed form. The log-likelihood is summed in decimals with that variance.
check() tests on the reference that its estimate maximises its own exact log-likelihood: nudging any of mu, kappa,
sigma by 1% lowers it.
"""
from decimal import Decimal as D, localcontext

PREC = 40


def _dec(v):
    return D(repr(float(v)))


def _integral(kappa, dt, panels=2000):
    h = dt / panels
    tot = D(0)
    for i in range(panels + 1):
        w = 1 if i in (0, panels) else (4 if i % 2 else 2)
        tot += w * (-2 * kappa * h * i).exp()
    return tot * h / 3


def _golden(f, lo, hi, tol):
    g = (D(5).sqrt() - 1) / 2
    a, b = lo, hi
    c, d = b - g * (b - a), a + g * (b - a)
    fc, fd = f(c), f(d)
    while b - a > tol:
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - g * (b - a)
            fc = f(c)
        else:
            a, c, fc = c, d, fd
            d = a + g * (b - a)
            fd = f(d)
    return (a + b) / 2


def _fit(u, w, dt, with_intercept):
    m = len(u)
    ub, wb = (sum(u) / m, sum(w) / m) if with_intercept else (D(0), D(0))

    def rss(phi):
        c = wb - phi * ub
        return sum((b - c - phi * a) ** 2 for a, b in zip(u, w))

    tol = D(10) ** -24
    phi = _golden(rss, D(0), D(1), tol)
    if phi < D(10) ** -20 or phi > 1 - D(10) ** -20:
        return None
    r = rss(phi)
    if r <= D(10) ** -20 * sum(b * b for b in w):     # a numerical optimiser cannot hit RSS = 0 exactly
        return None
    v = r / m
    kappa = -phi.ln() / dt
    sigma = (v / _integral(kappa, dt)).sqrt()
    return wb - phi * ub, phi, kappa, sigma


def ou_mle(xs, dt):
    if len(xs) < 3:
        return None
    with localcontext() as ctx:
        ctx.prec = PREC
        X = [_dec(v) for v in xs]
        if len(set(X[:-1])) == 1:
            return None
        f = _fit(X[:-1], X[1:], _dec(dt), True)
        if f is None:
            return None
        c, phi, kappa, sigma = f
        return [float(c / (1 - phi)), float(kappa), float(sigma)]


def ou_mle_known_mean(xs, dt, mu):
    if len(xs) < 2:
        return None
    with localcontext() as ctx:
        ctx.prec = PREC
        M = _dec(mu)
        X = [_dec(v) - M for v in xs]
        if all(v == 0 for v in X[:-1]):
            return None
        f = _fit(X[:-1], X[1:], _dec(dt), False)
        return None if f is None else [float(f[2]), float(f[3])]


def ou_loglik(xs, dt, mu, kappa, sigma):
    with localcontext() as ctx:
        ctx.prec = PREC
        X, M, K, S, h = [_dec(v) for v in xs], _dec(mu), _dec(kappa), _dec(sigma), _dec(dt)
        v = S * S * _integral(K, h)
        phi = (-K * h).exp()
        pi = D("3.14159265358979323846264338327950288419716939937510")
        ss = sum((b - M - (a - M) * phi) ** 2 for a, b in zip(X[:-1], X[1:]))
        m = len(X) - 1
        return float(-D(m) / 2 * (2 * pi * v).ln() - ss / (2 * v))


def check(ref):
    import math
    import random
    rng = random.Random(21)
    fails = []
    for trial in range(15):
        kappa, mu, sigma, dt = rng.uniform(0.5, 10), rng.uniform(-2, 2), rng.uniform(0.2, 2), rng.choice([1 / 252, 0.1, 1.0])
        phi = math.exp(-kappa * dt)
        sd = sigma * math.sqrt((1 - phi * phi) / (2 * kappa))
        x, xs = mu, []
        for _ in range(rng.randint(50, 400)):
            xs.append(round(x, 4))
            x = mu + phi * (x - mu) + rng.gauss(0, sd)
        est = ref["ou_mle"](xs, dt)
        if est is None:
            continue
        best = ref["ou_loglik"](xs, dt, *est)
        for i in range(3):
            for f in (0.99, 1.01):
                p = list(est)
                p[i] = p[i] * f if p[i] != 0 else 0.01
                if ref["ou_loglik"](xs, dt, *p) > best + 1e-9 * abs(best):
                    fails.append(f"moving parameter {i} by a factor {f} raises the log-likelihood (trial {trial})")
    return fails
