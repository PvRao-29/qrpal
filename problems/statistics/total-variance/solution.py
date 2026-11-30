"""Within / between decomposition of variance, and the law of total variance.

For a value x in group g, write x - m = (x - m_g) + (m_g - m). Squaring and summing over the group, the
cross term is 2 (m_g - m) * sum (x - m_g) = 0, because deviations from a group's own mean sum to zero. So

    sum_all (x - m)^2 = sum_g sum_{x in g} (x - m_g)^2 + sum_g n_g (m_g - m)^2

and dividing by N gives  total = within + between  with size weights n_g / N and population variances.

variance_explained = between / total. It is the R^2 of regressing x on group dummies: the fitted value is the
group mean, so RSS / N = within.

mixture_variance is the same identity for a random variable, Var(X) = E[Var(X | G)] + Var(E[X | G]):
sum_g w_g s_g^2 + sum_g w_g (mu_g - mu)^2 with mu = sum_g w_g mu_g.

The reference computes `total` straight from the pooled data, not as within + between.

Time O(N), space O(N) for the pooled list.
"""


def _mean(xs):
    return sum(xs) / len(xs)


def _pvar(xs):
    m = _mean(xs)
    return sum((x - m) ** 2 for x in xs) / len(xs)


def variance_decomposition(groups):
    pooled = [x for g in groups for x in g]
    n = len(pooled)
    m = _mean(pooled)
    within = sum(len(g) * _pvar(g) for g in groups) / n
    between = sum(len(g) * (_mean(g) - m) ** 2 for g in groups) / n
    return [within, between, _pvar(pooled)]


def variance_explained(groups):
    within, between, total = variance_decomposition(groups)
    if total == 0:
        return None
    return between / total


def mixture_variance(weights, means, sds):
    mu = sum(w * m for w, m in zip(weights, means))
    within = sum(w * s * s for w, s in zip(weights, sds))
    between = sum(w * (m - mu) ** 2 for w, m in zip(weights, means))
    return within + between
