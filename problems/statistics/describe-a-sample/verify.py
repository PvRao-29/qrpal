"""Independent oracle for Describe a Sample, in exact rational arithmetic.

- sample variance by the pairwise identity  s^2 = sum_{i<j} (x_i - x_j)^2 / (n (n - 1)),  which never forms the
  mean (the reference subtracts the mean);
- z-scores and the standard error from that exact variance, with the square root taken in 40-digit decimal;
- Var(aX + bY) as the quadratic form w' S w summed entry by entry over the 2x2 covariance matrix;
- the variance of an average as the sum of all n^2 entries of the equicorrelated covariance matrix, over n^2.
"""
from decimal import Decimal, localcontext
from fractions import Fraction as F


def _var(xs):
    n = len(xs)
    if n < 2:
        return None
    q = [F(x) for x in xs]
    return sum((q[i] - q[j]) ** 2 for i in range(n) for j in range(i + 1, n)) / (n * (n - 1))


def _sqrt(fr):
    with localcontext() as c:
        c.prec = 40
        return (Decimal(fr.numerator) / Decimal(fr.denominator)).sqrt()


def sample_variance(xs):
    v = _var(xs)
    return None if v is None else float(v)


def standard_error(xs):
    v = _var(xs)
    return None if v is None else float(_sqrt(v / len(xs)))


def z_scores(xs):
    v = _var(xs)
    if v is None or v == 0:
        return None
    m, s = sum(F(x) for x in xs) / len(xs), _sqrt(v)
    with localcontext() as c:
        c.prec = 40
        return [float((Decimal((F(x) - m).numerator) / Decimal((F(x) - m).denominator)) / s) for x in xs]


def var_of_linear(var_x, var_y, cov, a, b):
    S = [[F(var_x), F(cov)], [F(cov), F(var_y)]]
    w = [F(a), F(b)]
    return float(sum(w[i] * S[i][j] * w[j] for i in range(2) for j in range(2)))


def var_of_mean(sigma, n, rho):
    s2, r = F(sigma) ** 2, F(rho)
    total = sum(s2 if i == j else r * s2 for i in range(n) for j in range(n))
    return float(total / (n * n))


def check(ref):
    """Shift and scale: the variance ignores a shift and scales by c^2; z-scores are unchanged by both."""
    import random
    rng, fails = random.Random(11), []
    for _ in range(20):
        xs = [rng.uniform(-50, 50) for _ in range(rng.randint(2, 30))]
        c, d = rng.uniform(0.5, 3), rng.uniform(-100, 100)
        ys = [c * x + d for x in xs]
        v, w = ref["sample_variance"](xs), ref["sample_variance"](ys)
        if abs(w - c * c * v) > 1e-8 * max(1, abs(w)):
            fails.append(f"Var(cX + d) != c^2 Var(X) for n = {len(xs)}")
        zx, zy = ref["z_scores"](xs), ref["z_scores"](ys)
        if any(abs(p - q) > 1e-8 for p, q in zip(zx, zy)):
            fails.append("z-scores change under a positive affine map")
    return fails
