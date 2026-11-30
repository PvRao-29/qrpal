"""Independent oracle for james-stein: the shrinkage constant is not typed in, it is derived numerically.

The empirical-Bayes argument says the factor sigma2 / (sigma2 + tau2) is estimated without bias by
c sigma2 / ||x||^2 with c = 1 / E[1 / chi2_k], where k = p when shrinking to zero and k = p - 1 when shrinking to
the grand mean (one degree of freedom goes to the mean). Here E[1 / chi2_k] is computed by adaptive
Gauss-Legendre quadrature of the chi-square density (after s = u^2, which removes the endpoint singularity),
so a reference that used p, p - 1 or p - 3 in the wrong place disagrees. The estimates are then formed in
exact rational arithmetic from the inputs (read as the decimals they are written as), with the constant rounded
to the nearest integer only after checking that the integral really is that integer to 1e-10.

check(ref): equivariance under permutations and sign flips, scale equivariance
(delta(c x; c^2 sigma2) = c delta(x; sigma2)), the positive-part estimate is never longer than x, and a seeded
simulation of the risk at theta = 0, which must be close to 2 sigma2 for the plain estimator and below it for the
positive part."""
import math
import random
from fractions import Fraction as F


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


GL = _legendre(12)


def _gl(f, lo, hi):
    c, r = (lo + hi) / 2, (hi - lo) / 2
    return r * sum(w * f(c + r * x) for x, w in GL)


def _adapt(f, lo, hi, whole, tol, depth=0):
    mid = (lo + hi) / 2
    left, right = _gl(f, lo, mid), _gl(f, mid, hi)
    if depth > 40 or abs(left + right - whole) <= tol:
        return left + right
    return _adapt(f, lo, mid, left, tol / 2, depth + 1) + _adapt(f, mid, hi, right, tol / 2, depth + 1)


_CACHE = {}


def _constant(k):
    """1 / E[1 / chi2_k], by quadrature: E[1/S] = int_0^inf f_k(s) / s ds, s = u^2."""
    if k not in _CACHE:
        logc = -(k / 2) * math.log(2) - math.lgamma(k / 2)

        def g(u):           # f_k(u^2) / u^2 * 2u
            if u == 0:
                return 0.0 if k > 3 else 2 * math.exp(logc)
            return 2 * math.exp(logc + (k - 3) * math.log(u) - u * u / 2)
        val = _adapt(g, 0.0, 60.0, _gl(g, 0.0, 60.0), 1e-15)
        c = 1 / val
        assert abs(c - round(c)) < 1e-10, (k, c)
        _CACHE[k] = int(round(c))
    return _CACHE[k]


def _q(v):
    return F(repr(float(v)))


def _shrink(x, sigma2, centre, k, plus):
    xs = [_q(v) for v in x]
    s2 = _q(sigma2)
    m = sum(xs) / len(xs) if centre else F(0)
    d = [v - m for v in xs]
    ss = sum(v * v for v in d)
    if ss == 0:
        return None
    f = 1 - _constant(k) * s2 / ss
    if plus and f < 0:
        f = F(0)
    return [float(m + f * v) for v in d]


def james_stein(x, sigma2):
    return _shrink(x, sigma2, False, len(x), False)


def james_stein_plus(x, sigma2):
    out = _shrink(x, sigma2, False, len(x), True)
    return [0.0] * len(x) if out is None else out


def james_stein_to_mean(x, sigma2):
    out = _shrink(x, sigma2, True, len(x) - 1, True)
    return [float(sum(_q(v) for v in x) / len(x))] * len(x) if out is None else out


def _close(a, b, tol=1e-9):
    return all(math.isclose(u, v, rel_tol=tol, abs_tol=1e-12) for u, v in zip(a, b))


def check(ref):
    rng = random.Random(11)
    fails = []
    for trial in range(30):
        p = rng.randint(3, 12)
        x = [rng.gauss(0, 2) for _ in range(p)]
        s2 = rng.uniform(0.1, 3)
        for name in ("james_stein", "james_stein_plus") + (("james_stein_to_mean",) if p >= 4 else ()):
            base = ref[name](x, s2)
            perm = list(range(p))
            rng.shuffle(perm)
            signs = [rng.choice((-1, 1)) for _ in range(p)]
            moved = ref[name]([signs[i] * x[perm[i]] for i in range(p)], s2)
            if name != "james_stein_to_mean" and not _close(moved, [signs[i] * base[perm[i]] for i in range(p)]):
                fails.append(f"{name} is not equivariant under permutation and sign flips (trial {trial})")
            c = rng.uniform(0.2, 5)
            if not _close(ref[name]([c * v for v in x], c * c * s2), [c * v for v in base]):
                fails.append(f"{name} is not scale equivariant (trial {trial})")
        plus = ref["james_stein_plus"](x, s2)
        if sum(v * v for v in plus) > sum(v * v for v in x) * (1 + 1e-12):
            fails.append(f"positive-part estimate longer than x (trial {trial})")
    # risk at theta = 0 by simulation: plain JS has risk exactly 2 sigma2 for every p >= 3
    p, s2, n = 8, 1.5, 20000
    loss_js = loss_plus = 0.0
    sq_js = 0.0
    for _ in range(n):
        x = [rng.gauss(0, math.sqrt(s2)) for _ in range(p)]
        a = sum(v * v for v in ref["james_stein"](x, s2))
        b = sum(v * v for v in ref["james_stein_plus"](x, s2))
        loss_js += a
        sq_js += a * a
        loss_plus += b
    mean = loss_js / n
    se = math.sqrt(max(sq_js / n - mean * mean, 0) / n)
    if abs(mean - 2 * s2) > 5 * se:
        fails.append(f"simulated risk of james_stein at theta = 0 is {mean:.4f} +- {se:.4f}, theory {2 * s2}")
    if loss_plus / n >= mean:
        fails.append("the positive-part estimate does not beat the plain one at theta = 0")
    return fails
