"""A one-parameter exponential family built by tilting a finite base measure.

p_eta(x) = h(x) exp(eta x - A(eta)) on the support values, with A(eta) = log sum_x h(x) e^(eta x).
Differentiating A under the sum: A'(eta) = E_eta[X] and A''(eta) = Var_eta(X) (> 0, so A is strictly convex).

Likelihood of an iid sample: log P(xs | eta) = sum log h(x_i) + eta sum x_i - n A(eta). The data enter only through
sum x_i, which is therefore sufficient: the log likelihood ratio is n ((eta1 - eta0) xbar - (A(eta1) - A(eta0))).
The score is n (xbar - A'(eta)), so the MLE matches the mean: A'(eta_hat) = xbar. A' increases strictly from
min(values) to max(values), so a finite solution exists iff min < xbar < max (and the support has 2+ points).

Numerics. A is a log-sum-exp, shifted by the largest exponent. The variance is the weighted sum of squared
deviations from the mean, never E[X^2] - E[X]^2, which cancels when eta is large and the law sits on one point.
A(eta1) - A(eta0) is computed as one shifted log-sum-exp of the ratio of the two sums. The MLE solves
A'(eta) = xbar by Newton's method safeguarded by bisection.

Time O(k) per evaluation for k support points; the MLE needs O(k log(1/eps)).
"""
import math


def _logs(values, weights, eta):
    return [math.log(w) + eta * x for x, w in zip(values, weights)]


def _probs(values, weights, eta):
    z = _logs(values, weights, eta)
    m = max(z)
    e = [math.exp(t - m) for t in z]
    s = math.fsum(e)
    return [t / s for t in e], m + math.log(s)


def _mean_var(values, p):
    mean = math.fsum(pi * x for pi, x in zip(p, values))
    var = math.fsum(pi * (x - mean) ** 2 for pi, x in zip(p, values))
    return mean, var


def tilted_family(values, weights, eta):
    p, a = _probs(values, weights, eta)
    mean, var = _mean_var(values, p)
    return [a, mean, var]


def tilted_log_lr(values, weights, xs, eta1, eta0):
    n = len(xs)
    if n == 0:
        return 0.0
    # A(eta1) - A(eta0) = log sum_x p_eta0(x) e^((eta1 - eta0) x): no difference of two large numbers
    p0, _ = _probs(values, weights, eta0)
    d = eta1 - eta0
    z = [math.log(p) + d * x for p, x in zip(p0, values) if p > 0]
    m = max(z)
    da = m + math.log(math.fsum(math.exp(t - m) for t in z))
    return d * math.fsum(xs) - n * da


def tilted_mle(values, weights, xs):
    if not xs or len(values) < 2:
        return None
    xbar = math.fsum(xs) / len(xs)
    lo_v, hi_v = min(values), max(values)
    if not (lo_v < xbar < hi_v):
        return None
    lo, hi = -1.0, 1.0
    while tilted_family(values, weights, lo)[1] > xbar:
        lo *= 2
    while tilted_family(values, weights, hi)[1] < xbar:
        hi *= 2
    eta = 0.5 * (lo + hi)
    for _ in range(200):
        _, mean, var = tilted_family(values, weights, eta)
        if mean > xbar:
            hi = eta
        else:
            lo = eta
        step = eta - (mean - xbar) / var if var > 0 else None
        new = step if step is not None and lo < step < hi else 0.5 * (lo + hi)
        if abs(new - eta) <= 1e-15 * max(1.0, abs(eta)):
            return new
        eta = new
    return eta
