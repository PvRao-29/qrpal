"""Independent oracle for gradient-descent.

- gd: the iteration as an exact affine map, b <- (I - lr H) b + lr X'y / n with H = X'X / n, in fractions (the
  reference forms residuals and gradients);
- extreme eigenvalues of H by Sylvester's law of inertia (the number of negative LDL' pivots of H - lam I counts the
  eigenvalues below lam), bisected in 50-digit decimals, instead of Jacobi rotations;
- max_stable_lr = 2 / lambda_max (None when H is zero); contraction_factor = max |1 - lr lambda| over the extremes.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def gd(X, y, lr, steps):
    n, p = len(X), len(X[0])
    Xq, Y, a = [[F(v) for v in r] for r in X], [F(v) for v in y], F(lr)
    H = [[sum(r[i] * r[j] for r in Xq) / n for j in range(p)] for i in range(p)]
    c = [sum(r[i] * yy for r, yy in zip(Xq, Y)) / n for i in range(p)]
    M = [[(1 if i == j else 0) - a * H[i][j] for j in range(p)] for i in range(p)]
    b = [F(0)] * p
    for _ in range(steps):
        b = [sum(M[i][j] * b[j] for j in range(p)) + a * c[i] for i in range(p)]
    return [float(v) for v in b]


def _below(A, lam):
    n = len(A)
    M = [[A[i][j] - (lam if i == j else 0) for j in range(n)] for i in range(n)]
    neg = 0
    for k in range(n):
        piv = M[k][k] if M[k][k] != 0 else D("1e-45")
        neg += piv < 0
        for i in range(k + 1, n):
            f = M[i][k] / piv
            for j in range(k + 1, n):
                M[i][j] -= f * M[k][j]
    return neg


def _extremes(X):
    n, p = len(X), len(X[0])
    H = [[D(sum(F(r[i]) * F(r[j]) for r in X).numerator) / D(sum(F(r[i]) * F(r[j]) for r in X).denominator) / n
          for j in range(p)] for i in range(p)]
    bound = max(sum(abs(v) for v in row) for row in H) + 1

    def kth(k):
        lo, hi = -bound, bound
        for _ in range(200):
            mid = (lo + hi) / 2
            if _below(H, mid) <= k:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2
    return kth(0), kth(p - 1)


def max_stable_lr(X):
    if all(v == 0 for r in X for v in r):
        return None
    with localcontext() as c:
        c.prec = 50
        return float(2 / _extremes(X)[1])


def contraction_factor(X, lr):
    with localcontext() as c:
        c.prec = 50
        lo, hi = _extremes(X)
        a = D(repr(float(lr)))
        return float(max(abs(1 - a * lo), abs(1 - a * hi)))
