"""Independent oracle for Within and Between, in exact fractions, never using the law of total variance.

- Population variances by the pairwise identity Var = (1/2) sum_i sum_j (x_i - x_j)^2 / n^2 (raw moments for a
  pooled sample too large for O(n^2));
- between-group variance as a weighted pairwise sum over group means, sum_{g<h} n_g n_h (m_g - m_h)^2 / N^2;
- the mixture: replace component g by the two-point distribution mu_g +- sigma_g (probability w_g / 2 each),
  which has the same mean and variance, then take the variance of that discrete distribution pairwise.
"""
from fractions import Fraction as F


def _pairwise_var(xs, ps=None):
    n = len(xs)
    if ps is None:
        if n > 600:
            q = [F(x) for x in xs]
            m = sum(q) / n
            return sum(x * x for x in q) / n - m * m
        ps = [F(1, n)] * n
    q = [F(x) for x in xs]
    return sum(ps[i] * ps[j] * (q[i] - q[j]) ** 2 for i in range(n) for j in range(i + 1, n))


def _parts(groups):
    N = sum(len(g) for g in groups)
    within = sum(F(len(g), N) * _pairwise_var(g) for g in groups)
    means = [sum(F(x) for x in g) / len(g) for g in groups]
    sizes = [len(g) for g in groups]
    between = sum(sizes[a] * sizes[b] * (means[a] - means[b]) ** 2
                  for a in range(len(groups)) for b in range(a + 1, len(groups))) / (N * N)
    total = _pairwise_var([x for g in groups for x in g])
    return within, between, total


def variance_decomposition(groups):
    return [float(x) for x in _parts(groups)]


def variance_explained(groups):
    _, between, total = _parts(groups)
    return None if total == 0 else float(between / total)


def mixture_variance(weights, means, sds):
    pts, ps = [], []
    for w, m, s in zip(weights, means, sds):
        for sign in (1, -1):
            pts.append(F(m) + sign * F(s))
            ps.append(F(w) / 2)
    return float(_pairwise_var(pts, ps))
