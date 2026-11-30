"""Gradient descent on least squares, and why the step size has a ceiling.

L(b) = ||y - X b||^2 / (2n) has gradient g(b) = X'(X b - y) / n and constant Hessian H = X'X / n.
One step is b <- b - lr * g(b), all coordinates at once.

Why it works. Let b* be any minimiser (H b* = X'y / n). Then b_{k+1} - b* = (I - lr H)(b_k - b*). In the
eigenbasis of H the error along eigenvector i is multiplied by (1 - lr * lambda_i) every step, so

    the iterates converge for every start   <=>   |1 - lr * lambda_i| < 1 for all lambda_i > 0
                                            <=>   0 < lr < 2 / lambda_max,

and the worst per-step factor is max_i |1 - lr * lambda_i|, attained at lambda_min or lambda_max.

H is symmetric, so its eigenvalues come from cyclic Jacobi rotations: each rotation zeroes one off-diagonal
entry and the diagonal converges (quadratically) to the eigenvalues. Power iteration on H would also give
lambda_max, at a rate set by the gap between the top two eigenvalues.

gd: O(steps * n * p) time. Eigenvalues: O(n p^2 + p^3) per Jacobi sweep, a handful of sweeps.
"""
import math


def gd(X: list, y: list, lr: float, steps: int) -> list:
    n, p = len(X), len(X[0])
    b = [0.0] * p
    for _ in range(steps):
        resid = [sum(x * bj for x, bj in zip(row, b)) - yi for row, yi in zip(X, y)]
        grad = [sum(X[i][j] * resid[i] for i in range(n)) / n for j in range(p)]
        b = [bj - lr * gj for bj, gj in zip(b, grad)]
    return b


def _hessian(X):
    n, p = len(X), len(X[0])
    return [[sum(row[i] * row[j] for row in X) / n for j in range(p)] for i in range(p)]


def _eigenvalues(A):
    """Eigenvalues (ascending) of a symmetric matrix by cyclic Jacobi rotations."""
    p = len(A)
    A = [row[:] for row in A]
    scale = sum(A[i][i] ** 2 for i in range(p)) + 2 * sum(A[i][j] ** 2 for i in range(p) for j in range(i))
    for _ in range(60):
        off = sum(A[i][j] ** 2 for i in range(p) for j in range(i))
        if off <= 1e-30 * scale:
            break
        for i in range(p - 1):
            for j in range(i + 1, p):
                if A[i][j] == 0.0:
                    continue
                theta = (A[j][j] - A[i][i]) / (2.0 * A[i][j])
                t = math.copysign(1.0, theta) / (abs(theta) + math.hypot(theta, 1.0))
                c = 1.0 / math.hypot(t, 1.0)
                s = t * c
                for k in range(p):                     # columns i and j
                    aki, akj = A[k][i], A[k][j]
                    A[k][i], A[k][j] = c * aki - s * akj, s * aki + c * akj
                for k in range(p):                     # rows i and j
                    aik, ajk = A[i][k], A[j][k]
                    A[i][k], A[j][k] = c * aik - s * ajk, s * aik + c * ajk
    return sorted(A[i][i] for i in range(p))


def max_stable_lr(X: list):
    top = _eigenvalues(_hessian(X))[-1]
    if top <= 0.0:
        return None                                    # X is all zeros: the loss is flat, every step size "works"
    return 2.0 / top


def contraction_factor(X: list, lr: float) -> float:
    eig = _eigenvalues(_hessian(X))
    return max(abs(1.0 - lr * eig[0]), abs(1.0 - lr * eig[-1]))
