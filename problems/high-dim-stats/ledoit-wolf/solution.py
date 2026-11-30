"""Ledoit-Wolf shrinkage of a sample covariance towards a scaled identity.

Data: T observations (rows) of N variables. Centre each column, y_t = x_t - xbar, and S = (1/T) sum_t y_t y_t'.
Inner product <A, B> = trace(A B') / N, so ||I|| = 1 and ||A||^2 is the mean squared eigenvalue.

The estimator is Sigma_hat = delta m I + (1 - delta) S with m = <S, I> = trace(S) / N. The intensity minimising
E||Sigma_hat - Sigma||^2 is (to first order) Var-part / total-part, estimated by
    d2   = ||S - m I||^2                                     (dispersion of the sample eigenvalues around m)
    bb2  = (1/T^2) sum_t ||y_t y_t' - S||^2                  (estimated error variance of S: sum of the variances
                                                              of its entries, from the spread of the outer products)
    b2   = min(bb2, d2),        delta = b2 / d2   (0 when b2 = 0).
Clipping b2 at d2 keeps delta <= 1: the estimated noise cannot exceed the total dispersion.

Shrinking to a multiple of I keeps the eigenvectors of S and maps each eigenvalue lambda to
delta m + (1 - delta) lambda, so the trace is preserved and the condition number falls. The condition number of
Sigma_hat therefore comes from the extreme eigenvalues of S (cyclic Jacobi).

Time O(T N^2) to build S and bb2 (bb2 directly from the outer products, which avoids the cancellation in the
shortcut (1/T^2)(sum ||y_t||^4 - T ||S||^2)); O(N^3) per Jacobi sweep. Space O(N^2).
"""
import math


def _centre(X):
    T, N = len(X), len(X[0])
    mean = [sum(row[j] for row in X) / T for j in range(N)]
    return [[row[j] - mean[j] for j in range(N)] for row in X]


def _parts(X):
    Y = _centre(X)
    T, N = len(Y), len(Y[0])
    S = [[sum(y[i] * y[j] for y in Y) / T for j in range(N)] for i in range(N)]
    m = sum(S[i][i] for i in range(N)) / N
    d2 = sum((S[i][j] - (m if i == j else 0.0)) ** 2 for i in range(N) for j in range(N)) / N
    bb2 = 0.0
    for y in Y:
        bb2 += sum((y[i] * y[j] - S[i][j]) ** 2 for i in range(N) for j in range(N)) / N
    bb2 /= T * T
    b2 = min(bb2, d2)
    delta = 0.0 if b2 == 0 else b2 / d2
    return S, m, delta


def lw_shrinkage(X):
    return _parts(X)[2]


def lw_covariance(X):
    S, m, delta = _parts(X)
    N = len(S)
    return [[(1 - delta) * S[i][j] + (delta * m if i == j else 0.0) for j in range(N)] for i in range(N)]


def _jacobi_eigenvalues(A):
    n = len(A)
    S = [row[:] for row in A]
    for _ in range(100):
        off = sum(S[i][j] ** 2 for i in range(n) for j in range(i + 1, n))
        if off == 0 or off <= 1e-32 * sum(S[i][i] ** 2 for i in range(n)):
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if S[p][q] == 0.0:
                    continue
                theta = (S[q][q] - S[p][p]) / (2.0 * S[p][q])
                t = math.copysign(1.0, theta) / (abs(theta) + math.sqrt(theta * theta + 1.0))
                c = 1.0 / math.sqrt(t * t + 1.0)
                s = t * c
                for k in range(n):
                    a, b = S[k][p], S[k][q]
                    S[k][p], S[k][q] = c * a - s * b, s * a + c * b
                for k in range(n):
                    a, b = S[p][k], S[q][k]
                    S[p][k], S[q][k] = c * a - s * b, s * a + c * b
                S[p][q] = S[q][p] = 0.0
    return [S[i][i] for i in range(n)]


def lw_condition_number(X):
    S, m, delta = _parts(X)
    ev = _jacobi_eigenvalues(S)
    hi = delta * m + (1 - delta) * max(ev)
    lo = delta * m + (1 - delta) * max(min(ev), 0.0)
    if hi <= 0 or lo <= 1e-12 * hi:
        return None
    return hi / lo
