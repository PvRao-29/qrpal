"""Gradient, Hessian and minimiser of f(x) = x'Ax + b'x for a square A that need not be symmetric.

Write f = sum_ij A_ij x_i x_j + sum_i b_i x_i. The variable x_k appears as the first factor (row k of A) and as
the second factor (column k of A):

    df/dx_k = sum_j A_kj x_j + sum_i A_ik x_i + b_k        =>   grad f = (A + A') x + b
    d2f/dx_k dx_l = A_kl + A_lk                            =>   Hessian = A + A'

Only the symmetric part S = (A + A')/2 matters: x'Ax = x'Sx, and grad = 2 S x + b. The shortcut 2 A x + b is
right only when A is symmetric.

A unique minimiser exists iff S is positive definite, and then it solves the linear system (A + A') x = -b.
Definiteness is decided by Cholesky on H = A + A': every pivot (the number under the square root) must exceed
2e-9, i.e. 1e-9 on the scale of S. The same factor H = L L' then solves the system by two triangular solves.

Time O(n^2) for the gradient and Hessian, O(n^3) for the minimiser. Space O(n^2).
"""
import math

EPS = 1e-9


def gradient(A, b, x) -> list:
    n = len(x)
    return [sum((A[i][j] + A[j][i]) * x[j] for j in range(n)) + b[i] for i in range(n)]


def hessian(A) -> list:
    n = len(A)
    return [[A[i][j] + A[j][i] for j in range(n)] for i in range(n)]


def minimiser(A, b):
    n = len(A)
    H = hessian(A)
    L = [[0.0] * n for _ in range(n)]
    for j in range(n):                                   # Cholesky H = L L'
        d = H[j][j] - sum(L[j][k] ** 2 for k in range(j))
        if d <= 2 * EPS:
            return None                                  # symmetric part is not positive definite
        L[j][j] = math.sqrt(d)
        for i in range(j + 1, n):
            L[i][j] = (H[i][j] - sum(L[i][k] * L[j][k] for k in range(j))) / L[j][j]
    z = [0.0] * n
    for i in range(n):                                   # L z = -b
        z[i] = (-b[i] - sum(L[i][k] * z[k] for k in range(i))) / L[i][i]
    x = [0.0] * n
    for i in reversed(range(n)):                         # L' x = z
        x[i] = (z[i] - sum(L[k][i] * x[k] for k in range(i + 1, n))) / L[i][i]
    return x
