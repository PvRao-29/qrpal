"""Lasso: soft-thresholding and cyclic coordinate descent.

One coefficient. f(b) = 0.5 * sum (y_i - x_i b)^2 + lam |b| is convex. Away from b = 0 its derivative is
x'x b - x'y + lam sign(b); at b = 0 the subgradient is the interval [-x'y - lam, -x'y + lam]. So

    b = S(x'y, lam) / x'x,     S(z, lam) = sign(z) * max(|z| - lam, 0),

and b is exactly 0 whenever |x'y| <= lam. S is the soft-threshold operator.

Many coefficients. Holding the others fixed, the objective in b_j alone is the one-coefficient problem with y
replaced by the partial residual r_j = y - sum_{k != j} x_k b_k:

    b_j <- S(x_j'r_j, lam) / x_j'x_j.

Cycling j = 0..p-1 and always using the newest values is coordinate descent. The code keeps the full residual
r = y - X b up to date, so x_j'r_j = x_j'r + x_j'x_j b_j and each update costs O(n).

Time O(sweeps * n * p), space O(n * p).
"""


def soft_threshold(z: float, lam: float) -> float:
    if z > lam:
        return float(z - lam)
    if z < -lam:
        return float(z + lam)
    return 0.0


def lasso_1d(x: list, y: list, lam: float) -> float:
    xx = sum(v * v for v in x)
    if xx == 0:
        return 0.0
    return soft_threshold(sum(a * b for a, b in zip(x, y)), lam) / xx


def lasso_cd(X: list, y: list, lam: float, sweeps: int) -> list:
    n, p = len(X), len(X[0])
    cols = [[row[j] for row in X] for j in range(p)]
    sq = [sum(v * v for v in c) for c in cols]
    b = [0.0] * p
    r = [float(v) for v in y]                      # residual y - X b
    for _ in range(sweeps):
        for j in range(p):
            if sq[j] == 0:
                continue                           # an all-zero column keeps b_j = 0
            rho = sum(c * v for c, v in zip(cols[j], r)) + sq[j] * b[j]
            new = soft_threshold(rho, lam) / sq[j]
            if new != b[j]:
                step = new - b[j]
                for i in range(n):
                    r[i] -= cols[j][i] * step
                b[j] = new
    return b
