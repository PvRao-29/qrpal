"""Mutual information of jointly Gaussian variables, in bits.

I(X;Y) = h(Y) - h(Y | X). For a normal variable h = 1/2 log(2 pi e var), and given X = x, Y is normal with the
conditional variance, which does not depend on x. So I = 1/2 log(Var Y / Var(Y | X)).

- Bivariate normal, correlation rho: Var(Y | X) = (1 - rho^2) Var Y, so I = -1/2 log2(1 - rho^2). For |rho| < 1/2
  this is -1/2 log1p(-rho^2) (keeps tiny rho, where 1 - rho^2 rounds to 1); otherwise -1/2 log((1-|rho|)(1+|rho|)),
  where 1 - |rho| is exact (keeps rho near 1, where rho^2 has lost the digits of 1 - rho^2). |rho| = 1: infinite,
  None.
- Signal plus independent noise, Y = X + N: Var Y = s + n, Var(Y | X) = n, I = 1/2 log2(1 + s/n), via log1p.
  n = 0 with s > 0 is infinite: None.
- Follow-up, vectors: I = 1/2 [log det S_XX + log det S_YY - log det S] / log 2, determinants by Cholesky.

Time O(1) (O(d^3) for the follow-up); space O(1) (O(d^2)).
"""
import math

LN2 = math.log(2)


def mi_bits(rho):
    a = abs(rho)
    if a >= 1:
        return None
    if a < 0.5:
        return -0.5 * math.log1p(-a * a) / LN2
    return -0.5 * (math.log(1 - a) + math.log1p(a)) / LN2


def noisy_signal_mi_bits(signal_var, noise_var):
    if signal_var == 0:
        return 0.0
    if noise_var == 0:
        return None
    return 0.5 * math.log1p(signal_var / noise_var) / LN2


def _logdet(S):
    n = len(S)
    L = [[0.0] * n for _ in range(n)]
    out = 0.0
    for i in range(n):
        for j in range(i + 1):
            s = S[i][j] - math.fsum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                L[i][i] = math.sqrt(s)
                out += math.log(s)
            else:
                L[i][j] = s / L[j][j]
    return out


def gaussian_mi_bits(cov, k):
    X = [row[:k] for row in cov[:k]]
    Y = [row[k:] for row in cov[k:]]
    return 0.5 * (_logdet(X) + _logdet(Y) - _logdet(cov)) / LN2
