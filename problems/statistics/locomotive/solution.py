"""The locomotive (German tank) problem.

k distinct serials from 1..N, every k-subset equally likely, m = the largest one seen.

MLE: the likelihood of the sample is 1 / C(N, k) for every N >= m and 0 otherwise. It decreases in N, so
the maximiser is the smallest N that is still possible: N_hat = m.

Unbiased: P(max = j) = C(j-1, k-1) / C(N, k). With the hockey-stick identity,
E[m] = k (N + 1) / (k + 1). Solving for N gives the estimator  m (1 + 1/k) - 1, which is the only unbiased
estimator that depends on the data through m alone (m is a complete sufficient statistic), hence the
minimum-variance unbiased one.

Continuous version, n draws from U(0, theta): P(max <= x) = (x / theta)^n, so E[max] = n theta / (n + 1)
and (n + 1) / n * max is unbiased for theta.

Time O(k), space O(1).
"""


def estimate_n(serials):
    k = len(serials)
    m = max(serials)
    return [m, m * (1.0 + 1.0 / k) - 1.0]


def expected_sample_max(n, theta):
    return n * theta / (n + 1.0)


def unbiased_theta(xs):
    n = len(xs)
    return (n + 1.0) / n * max(xs)
