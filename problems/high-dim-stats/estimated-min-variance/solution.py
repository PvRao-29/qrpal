"""Out-of-sample and in-sample variance of an estimated global minimum-variance portfolio.

Returns r_t ~ N(mu, Sigma) i.i.d., N assets, T observations. S = sample covariance (column means removed, divisor
T - 1), so A = (T - 1) S ~ Wishart_N(n, Sigma) with n = T - 1 degrees of freedom (n = T when the mean is known and
not estimated). The plug-in weights w = S^-1 1 / (1' S^-1 1) do not depend on the divisor.

Reduction. Let Z = Sigma^-1/2 A Sigma^-1/2 ~ W_N(n, I) and a = Sigma^-1/2 1, so sigma2_min = 1 / (1' Sigma^-1 1)
= 1/||a||^2. Then w' Sigma w / sigma2_min = (a' Z^-2 a)/(a' Z^-1 a)^2 * ||a||^2, which by rotational invariance
of W(n, I) has the law of (Z^-2)_11 / ((Z^-1)_11)^2. With the block inverse this is 1 + ||Z22^-1 z21||^2, and
z21 | Z22 ~ N(0, Z22), so the conditional mean is 1 + tr(Z22^-1) with Z22 ~ W_{N-1}(n, I). E[W_k(n, I)^-1] =
I / (n - k - 1), hence

    E[w' Sigma w] / sigma2_min = 1 + (N - 1)/(n - N) = (n - 1)/(n - N)     (finite iff n > N; = 1 for N = 1).

In sample, w' S w = 1 / (1' S^-1 1) = (1/n) / (a' Z^-1 a); 1/(Z^-1)_11 ~ chi2_{n - N + 1}, so

    E[w' S w] / sigma2_min = (n - N + 1) / n                                (S invertible iff n >= N).

With the mean estimated, n = T - 1: out-of-sample (T - 2)/(T - N - 1), in-sample (T - N)/(T - 1).

Time O(1) for the ratios; O(N^3) for sigma2_min by Cholesky. Space O(N^2).
"""
import math


def _oos(N, n):
    if N == 1:
        return 1.0 if n >= 1 else None
    if n <= N:
        return None
    return (n - 1) / (n - N)


def oos_variance_ratio(n_assets, n_obs):
    return _oos(n_assets, n_obs - 1)


def oos_variance_ratio_known_mean(n_assets, n_obs):
    return _oos(n_assets, n_obs)


def in_sample_ratio(n_assets, n_obs):
    n = n_obs - 1
    if n < n_assets or n < 1:
        return None
    return (n - n_assets + 1) / n


def _min_variance(cov):
    n = len(cov)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = cov[i][j] - sum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                if s <= 1e-12:
                    return None
                L[i][i] = math.sqrt(s)
            else:
                L[i][j] = s / L[j][j]
    z = []
    for i in range(n):                       # L z = 1, then 1' Sigma^-1 1 = ||z||^2
        z.append((1.0 - sum(L[i][k] * z[k] for k in range(i))) / L[i][i])
    return 1.0 / sum(v * v for v in z)


def expected_oos_variance(cov, n_obs):
    s2 = _min_variance(cov)
    r = oos_variance_ratio(len(cov), n_obs)
    if s2 is None or r is None:
        return None
    return s2 * r
