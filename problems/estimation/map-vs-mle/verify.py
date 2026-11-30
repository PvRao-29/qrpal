"""Independent oracle for the MAP problem.

map_normal and map_laplace: no closed form. The posterior mode is found by bisection on the (sub)gradient of the
log posterior, evaluated exactly in rational arithmetic from the raw observations, so the sign at every step is
exact and the root is pinned to the last bit. map_risk: the bias and the mean squared error are integrated
numerically (Simpson's rule) against the sampling density of xbar, using the oracle's own map_normal on a
one-point sample; nothing is taken from the bias/variance formulas. check() tests that the MAP lies between the
prior mean and the sample mean, and that it beats the MLE in MSE exactly when (mu - m0)^2 < 2 tau2 + sigma2 / n."""
import math
from fractions import Fraction


def _bisect_root(grad, lo, hi):
    """Root of a decreasing function, by bisection on floats with exact signs."""
    for _ in range(2000):
        mid = (lo + hi) / 2
        if mid == lo or mid == hi:
            break
        g = grad(mid)
        if g == 0:
            return mid
        if g > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def _bracket(xs, m0):
    lo, hi = min(list(xs) + [m0]), max(list(xs) + [m0])
    return lo - 1.0 - abs(lo), hi + 1.0 + abs(hi)


def map_normal(xs, sigma2, m0, tau2):
    if not xs:
        return float(m0)
    fx, s2, t2, fm = [Fraction(x) for x in xs], Fraction(sigma2), Fraction(tau2), Fraction(m0)
    grad = lambda mu: sum(x - Fraction(mu) for x in fx) / s2 - (Fraction(mu) - fm) / t2
    return _bisect_root(grad, *_bracket(xs, m0))


def map_laplace(xs, sigma2, m0, b):
    if not xs:
        return float(m0)
    fx, s2, fb, fm = [Fraction(x) for x in xs], Fraction(sigma2), Fraction(b), Fraction(m0)
    smooth = lambda mu: sum(x - Fraction(mu) for x in fx) / s2
    if -1 / fb <= smooth(m0) <= 1 / fb:            # zero lies in the subdifferential at the kink
        return float(m0)
    if smooth(m0) > 1 / fb:                       # the mode is to the right of m0, where sign(mu - m0) = +1
        return _bisect_root(lambda mu: smooth(mu) - 1 / fb, m0, _bracket(xs, m0)[1])
    return _bisect_root(lambda mu: smooth(mu) + 1 / fb, _bracket(xs, m0)[0], m0)


def _simpson(f, a, b, steps=4000):
    h = (b - a) / steps
    return h / 3 * (f(a) + f(b) + sum((4 if i % 2 else 2) * f(a + i * h) for i in range(1, steps)))


def map_risk(mu, n, sigma2, m0, tau2):
    sd = math.sqrt(sigma2 / n)
    dens = lambda x: math.exp(-0.5 * ((x - mu) / sd) ** 2) / (sd * math.sqrt(2 * math.pi))
    # a sample of n points with mean x has the same MAP as n copies of x; use the one-point identity
    est = lambda x: map_normal([x] * 1, sigma2 / n, m0, tau2)
    lo, hi = mu - 12 * sd, mu + 12 * sd
    pts = 4000
    h = (hi - lo) / pts
    vals = [est(lo + i * h) for i in range(pts + 1)]
    wts = [1 if i in (0, pts) else (4 if i % 2 else 2) for i in range(pts + 1)]
    d = [dens(lo + i * h) for i in range(pts + 1)]
    mean_err = h / 3 * sum(w * di * (v - mu) for w, di, v in zip(wts, d, vals))
    mse = h / 3 * sum(w * di * (v - mu) ** 2 for w, di, v in zip(wts, d, vals))
    return [mean_err, mse - mean_err ** 2, mse]


def check(ref):
    import random
    rng = random.Random(5)
    fails = []
    for trial in range(200):
        n = rng.randint(1, 50)
        xs = [rng.gauss(0, 3) for _ in range(n)]
        s2, m0, t2 = rng.uniform(0.1, 5), rng.uniform(-3, 3), rng.uniform(0.01, 10)
        xbar = sum(xs) / n
        got = ref["map_normal"](xs, s2, m0, t2)
        if not (min(xbar, m0) - 1e-9 <= got <= max(xbar, m0) + 1e-9):
            fails.append(f"MAP {got} is not between the prior mean {m0} and the sample mean {xbar}")
        mu = rng.uniform(-6, 6)
        mse = ref["map_risk"](mu, n, s2, m0, t2)[2]
        lhs, rhs = (mu - m0) ** 2, 2 * t2 + s2 / n
        if abs(lhs - rhs) > 1e-6 * rhs and (mse < s2 / n) != (lhs < rhs):
            fails.append(f"MAP should beat the MLE exactly when (mu - m0)^2 < 2 tau2 + sigma2 / n (trial {trial})")
    return fails
