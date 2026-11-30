"""KL divergence between Gaussians, in nats.

D(p || q) = E_p[log p(X) - log q(X)]. For p = N(m1, s1^2), q = N(m2, s2^2):
    log p(x) - log q(x) = log(s2/s1) - (x - m1)^2 / (2 s1^2) + (x - m2)^2 / (2 s2^2),
and E_p[(x - m1)^2] = s1^2, E_p[(x - m2)^2] = s1^2 + (m1 - m2)^2, so with u = s1^2/s2^2 - 1:
    D = 1/2 (u - log(1 + u)) + (m1 - m2)^2 / (2 s2^2).
The variance part u - log(1 + u) >= 0 vanishes only at u = 0; for small |u| it is u^2/2 - u^3/3 + ..., summed as
a series so that nearly equal variances do not cancel (u is formed as (s1 - s2)(s1 + s2)/s2^2). Otherwise
log(1 + u) is taken as 2 log(s1/s2), which stays accurate when s1 << s2 and u is a rounded -1.

Independent coordinates add (the log density is a sum), so the diagonal case is a sum of univariate terms.

Full covariance (follow-up): D = 1/2 [tr(S2^-1 S1) + (m2 - m1)' S2^-1 (m2 - m1) - d + log det S2 - log det S1],
with Cholesky factors S1 = L1 L1', S2 = L2 L2': tr(S2^-1 S1) = ||L2^-1 L1||_F^2 and log det S = 2 sum log diag L.

Time O(1), O(d) diagonal, O(d^3) full; space O(d^2).
"""
import math


def _variance_part(sigma1, sigma2):
    """t - 1 - log t for t = (sigma1 / sigma2)^2, without cancellation when t is near 1."""
    u = (sigma1 - sigma2) * (sigma1 + sigma2) / (sigma2 * sigma2)      # t - 1
    if abs(u) < 1e-3:
        return math.fsum((-1) ** k * u ** k / k for k in range(2, 12))
    return u - 2 * math.log(sigma1 / sigma2)


def kl_normal(mu1, sigma1, mu2, sigma2):
    z = (mu1 - mu2) / sigma2
    return 0.5 * _variance_part(sigma1, sigma2) + 0.5 * z * z


def kl_diag_normal(mu1, sigma1, mu2, sigma2):
    return math.fsum(kl_normal(a, b, c, d) for a, b, c, d in zip(mu1, sigma1, mu2, sigma2))


def _cholesky(S):
    n = len(S)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = S[i][j] - math.fsum(L[i][k] * L[j][k] for k in range(j))
            L[i][j] = math.sqrt(s) if i == j else s / L[j][j]
    return L


def _forward(L, b):
    x = []
    for i in range(len(L)):
        x.append((b[i] - math.fsum(L[i][k] * x[k] for k in range(i))) / L[i][i])
    return x


def kl_mvn(mu1, cov1, mu2, cov2):
    d = len(mu1)
    L1, L2 = _cholesky(cov1), _cholesky(cov2)
    tr = 0.0
    for j in range(d):                                   # column j of L2^-1 L1
        col = _forward(L2, [L1[i][j] for i in range(d)])
        tr += math.fsum(c * c for c in col)
    m = _forward(L2, [b - a for a, b in zip(mu1, mu2)])
    maha = math.fsum(c * c for c in m)
    logdet = 2 * math.fsum(math.log(L2[i][i]) - math.log(L1[i][i]) for i in range(d))
    return 0.5 * (tr + maha - d + logdet)
