"""Independent oracle for james-stein-risk: numerical integration, no Poisson mixtures, no incomplete gammas.

- E[1/S] for S ~ noncentral chi2_p(lam) from its Laplace transform: E[1/S] = int_0^inf E[e^{-tS}] dt with
  E[e^{-tS}] = (1 + 2t)^{-p/2} exp(-lam t / (1 + 2t)). The substitution t = (1 - w^2) / (2 w^2) maps it to
  int_0^1 w^{p-3} exp(-lam (1 - w^2) / 2) dw, a smooth integrand, done in u = 1 - w by adaptive Gauss-Legendre on
  panels that close in geometrically on u = 0 (where the mass sits when lam is large). R_JS = sigma^2 (p - (p-2)^2 E[1/S]).
- Positive part: R+ = R_JS + E[(||theta||^2 - L_JS) 1{||x||^2 < p - 2}], integrated directly over the ball. Split x
  into its component x1 along theta, x1 ~ N(t, 1), and the length q of the rest, q^2 ~ chi2_{p-1}, then go to
  polar coordinates x1 = r cos phi, q = r sin phi on r < sqrt(p - 2). In these coordinates every singular factor
  (1/||x||^2, the chi-square density at 0) is multiplied away and the integrand is smooth; nested adaptive
  Gauss-Legendre in r and phi.

check(ref): the risk of James-Stein is below p sigma^2 everywhere, increasing in ||theta||, and equal to
2 sigma^2 at 0; the positive part is below James-Stein; and a seeded simulation of the loss agrees with
james_stein_plus_risk."""
import math
import random


def _legendre(n):
    nodes = []
    for i in range(1, n + 1):
        x = math.cos(math.pi * (i - 0.25) / (n + 0.5))
        for _ in range(100):
            p0, p1 = 1.0, x
            for k in range(2, n + 1):
                p0, p1 = p1, ((2 * k - 1) * x * p1 - (k - 1) * p0) / k
            dp = n * (x * p1 - p0) / (x * x - 1)
            dx = p1 / dp
            x -= dx
            if abs(dx) < 1e-16:
                break
        nodes.append((x, 2 / ((1 - x * x) * dp * dp)))
    return nodes


GL = _legendre(16)


def _gl(f, lo, hi):
    c, r = (lo + hi) / 2, (hi - lo) / 2
    return r * sum(w * f(c + r * x) for x, w in GL)


def _adapt(f, lo, hi, whole, tol, depth=0):
    mid = (lo + hi) / 2
    left, right = _gl(f, lo, mid), _gl(f, mid, hi)
    if depth > 18 or abs(left + right - whole) <= tol:
        return left + right
    return _adapt(f, lo, mid, left, tol / 2, depth + 1) + _adapt(f, mid, hi, right, tol / 2, depth + 1)


def _integral(f, lo, hi, rtol, atol=1e-300):
    whole = _gl(f, lo, hi)
    return _adapt(f, lo, hi, whole, max(rtol * abs(whole), atol))


def _inv_mean(p, lam):
    """int_0^1 w^(p-3) exp(-lam (1 - w^2) / 2) dw, written in u = 1 - w (so 1 - w^2 = u (2 - u) has no cancellation),
    on panels [2^j / lam, 2^(j+1) / lam] that resolve the peak at u = 0 when lam is large."""
    def f(u):
        if u >= 1:
            return 1.0 * math.exp(-lam / 2) if p == 3 else 0.0
        return math.exp((p - 3) * math.log1p(-u) - lam * u * (2 - u) / 2)
    scale = max(lam, 1.0)
    cuts = [0.0]
    j = 0
    while cuts[-1] < 1:
        cuts.append(min(1.0, 2 ** j / scale))
        j += 1
    return sum(_integral(f, a, b, 1e-14, 1e-18 / (lam + p)) for a, b in zip(cuts, cuts[1:]))


def james_stein_risk(p, theta_norm, sigma):
    lam = (theta_norm / sigma) ** 2
    return sigma * sigma * (p - (p - 2) ** 2 * _inv_mean(p, lam))


def _correction(p, t):
    """E[(t^2 - L_JS) 1{S < c}] for sigma = 1, by a polar integral over the ball S < c."""
    c = p - 2.0
    m = p - 1
    logK = math.log(2) - 0.5 * math.log(2 * math.pi) - (m / 2) * math.log(2) - math.lgamma(m / 2)

    def inner(r):
        def g(phi):
            cp, sp = math.cos(phi), math.sin(phi)
            if sp <= 0:
                return 0.0
            s = r * r
            expo = logK - (s - 2 * r * t * cp + t * t) / 2 + (p - 2) * math.log(sp)
            # D * r^(p-1), D = -(s - 2c + c^2/s) + 2 (1 - c/s) x1 t, factored as
            # r^(p-3) [-(s - c)^2 + 2 t cos(phi) r (s - c)] so that nothing cancels near the sphere s = c
            expo += (p - 3) * math.log(r)
            dr = -(s - c) ** 2 + 2 * t * cp * r * (s - c)
            return math.exp(expo) * dr
        size = _gl(lambda x: abs(g(x)), 0.0, math.pi)        # the integrand changes sign: tolerance on |g|
        return _integral(g, 0.0, math.pi, 1e-11, 1e-12 * size + 1e-300)
    size = _gl(lambda x: abs(inner(x)), 0.0, math.sqrt(c))
    return _integral(inner, 0.0, math.sqrt(c), 1e-10, 1e-11 * size + 1e-300)


def james_stein_plus_risk(p, theta_norm, sigma):
    t = theta_norm / sigma
    return sigma * sigma * (james_stein_risk(p, t, 1.0) + _correction(p, t))


TOLERANCE = {"rtol": 1e-9, "atol": 1e-12}


def check(ref):
    fails = []
    for p in (3, 4, 7, 25):
        prev = None
        for tn in (0.0, 0.5, 1.0, 2.0, 4.0, 8.0, 30.0):
            r = ref["james_stein_risk"](p, tn, 1.0)
            rp = ref["james_stein_plus_risk"](p, tn, 1.0)
            if not r < p:
                fails.append(f"p={p}, ||theta||={tn}: risk {r} not below p")
            if prev is not None and r < prev - 1e-12:
                fails.append(f"p={p}: risk decreases between norms (at {tn})")
            if rp > r + 1e-12:
                fails.append(f"p={p}, ||theta||={tn}: positive part {rp} above James-Stein {r}")
            prev = r
        if not math.isclose(ref["james_stein_risk"](p, 0.0, 1.7), 2 * 1.7 ** 2, rel_tol=1e-12):
            fails.append(f"p={p}: risk at theta = 0 is not 2 sigma^2")
    rng = random.Random(1961)
    p, tn, n = 6, 1.5, 40000
    theta = [tn] + [0.0] * (p - 1)
    tot = sq = 0.0
    for _ in range(n):
        x = [th + rng.gauss(0, 1) for th in theta]
        s = sum(v * v for v in x)
        f = max(0.0, 1 - (p - 2) / s)
        loss = sum((f * v - th) ** 2 for v, th in zip(x, theta))
        tot += loss
        sq += loss * loss
    mean = tot / n
    se = math.sqrt((sq / n - mean * mean) / n)
    want = ref["james_stein_plus_risk"](p, tn, 1.0)
    if abs(mean - want) > 5 * se:
        fails.append(f"simulated positive-part risk {mean:.4f} +- {se:.4f}, reference {want}")
    return fails
