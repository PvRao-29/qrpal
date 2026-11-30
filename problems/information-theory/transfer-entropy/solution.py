"""Transfer entropy, plug-in from discretised series, and exactly for a Gaussian VAR(1). Bits throughout.

TE_{X->Y} = I(Y_{t+1}; X_t^(l) | Y_t^(k)), the information the source's recent past adds about the target's next
value beyond the target's own past. As a conditional mutual information,
    TE = H(Y+, Yk) + H(Yk, Xl) - H(Yk) - H(Y+, Yk, Xl),
evaluated with the empirical distribution of the N = n - max(k, l) aligned samples t = max(k, l) - 1, ..., n - 2
(the plug-in estimate; every marginal is taken over the same samples, so the identity holds exactly).

Gaussian VAR(1): Z_{t+1} = A Z_t + e, Z = (X, Y), e ~ N(0, Q), stationary covariance S = A S A' + Q (a 3 x 3 linear
system for S_xx, S_xy, S_yy). Given (X_t, Y_t), Y_{t+1} has variance Q_yy; given Y_t alone it has
a_yx^2 Var(X_t | Y_t) + Q_yy, with Var(X_t | Y_t) = det S / S_yy. Mutual information of Gaussians is half the log of
the variance ratio:
    TE_{X->Y} = 1/2 log2(1 + a_yx^2 det S / (S_yy Q_yy)),
computed with log1p (so a weak coupling does not cancel). Symmetrically for Y -> X.

Time O(n) with hashing for the discrete estimate (O(1) for the Gaussian); space O(n).
"""
import math
from collections import Counter

LN2 = math.log(2)


def _h(counter, n):
    return -math.fsum(c / n * math.log(c / n) for c in counter.values())


def transfer_entropy(x, y, k, l):
    n = len(y)
    m = max(k, l)
    N = n - m
    if N < 1:
        return None
    full, yk_xl, yp_yk, yk = Counter(), Counter(), Counter(), Counter()
    for t in range(m - 1, n - 1):
        hy = tuple(y[t - k + 1:t + 1])
        hx = tuple(x[t - l + 1:t + 1])
        nxt = y[t + 1]
        full[(nxt, hy, hx)] += 1
        yk_xl[(hy, hx)] += 1
        yp_yk[(nxt, hy)] += 1
        yk[hy] += 1
    te = _h(yp_yk, N) + _h(yk_xl, N) - _h(yk, N) - _h(full, N)
    return max(0.0, te / LN2)          # a conditional MI is >= 0; clip rounding noise below 0


def lead_lag(x, y, k):
    a, b = transfer_entropy(x, y, k, k), transfer_entropy(y, x, k, k)
    if a is None or b is None:
        return None
    return a - b


def _stationary(A, Q):
    (a, b), (c, d) = A
    # unknowns s = (Sxx, Sxy, Syy); rows: S - A S A' = Q
    M = [[1 - a * a, -2 * a * b, -b * b],
         [-a * c, 1 - (a * d + b * c), -b * d],
         [-c * c, -2 * c * d, 1 - d * d]]
    rhs = [Q[0][0], Q[0][1], Q[1][1]]
    for i in range(3):                                   # Gaussian elimination with partial pivoting
        p = max(range(i, 3), key=lambda r: abs(M[r][i]))
        M[i], M[p], rhs[i], rhs[p] = M[p], M[i], rhs[p], rhs[i]
        for r in range(i + 1, 3):
            f = M[r][i] / M[i][i]
            M[r] = [u - f * v for u, v in zip(M[r], M[i])]
            rhs[r] -= f * rhs[i]
    s = [0.0] * 3
    for i in (2, 1, 0):
        s[i] = (rhs[i] - sum(M[i][j] * s[j] for j in range(i + 1, 3))) / M[i][i]
    return s


def gaussian_transfer_entropy(A, Q):
    sxx, sxy, syy = _stationary(A, Q)
    det = sxx * syy - sxy * sxy
    a_yx, a_xy = A[1][0], A[0][1]
    te_xy = 0.5 * math.log1p(a_yx * a_yx * det / (syy * Q[1][1])) / LN2
    te_yx = 0.5 * math.log1p(a_xy * a_xy * det / (sxx * Q[0][0])) / LN2
    return [te_xy, te_yx]
