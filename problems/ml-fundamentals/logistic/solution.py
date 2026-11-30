"""Logistic regression: loss, gradient and Newton's method (IRLS).

Model P(y_i = 1) = s(z_i), z_i = x_i . b, s(z) = 1 / (1 + e^-z). The mean negative log-likelihood is

    L(b) = (1/n) sum_i [ log(1 + e^{z_i}) - y_i z_i ].

Since d/dz log(1 + e^z) = s(z) and s'(z) = s(z)(1 - s(z)):

    gradient  g = (1/n) X'(p - y)            p_i = s(z_i)
    Hessian   H = (1/n) X' W X               W = diag(p_i (1 - p_i))

H is positive semidefinite, so L is convex, but g = 0 has no closed-form solution because p is nonlinear in b.
Newton's method solves the linearised equation instead:  b <- b - H^-1 g. Each step is a weighted least-squares
fit, hence "iteratively reweighted least squares".

Numerical care: log(1 + e^z) is computed as max(z, 0) + log1p(e^-|z|), and s(z) with e^-|z|, so nothing
overflows for large |z|.

Time O(n p) for the loss and gradient; O(steps * (n p^2 + p^3)) for Newton.
"""
import math


def _log1pexp(z):
    return max(z, 0.0) + math.log1p(math.exp(-abs(z)))


def _sigmoid(z):
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    e = math.exp(z)
    return e / (1.0 + e)


def _scores(X, b):
    return [sum(x * bj for x, bj in zip(row, b)) for row in X]


def _gradient(X, y, probs):
    n, p = len(X), len(X[0])
    return [sum(X[i][j] * (probs[i] - y[i]) for i in range(n)) / n for j in range(p)]


def log_loss_and_gradient(X: list, y: list, b: list) -> list:
    z = _scores(X, b)
    loss = sum(_log1pexp(zi) - yi * zi for zi, yi in zip(z, y)) / len(X)
    return [loss, _gradient(X, y, [_sigmoid(zi) for zi in z])]


def _solve(A, rhs):
    """Solve A x = rhs by Gaussian elimination with partial pivoting."""
    p = len(A)
    M = [list(A[i]) + [rhs[i]] for i in range(p)]
    for c in range(p):
        piv = max(range(c, p), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        for r in range(c + 1, p):
            f = M[r][c] / M[c][c]
            for k in range(c, p + 1):
                M[r][k] -= f * M[c][k]
    x = [0.0] * p
    for r in range(p - 1, -1, -1):
        x[r] = (M[r][p] - sum(M[r][k] * x[k] for k in range(r + 1, p))) / M[r][r]
    return x


def newton_fit(X: list, y: list, steps: int) -> list:
    n, p = len(X), len(X[0])
    b = [0.0] * p
    for _ in range(steps):
        probs = [_sigmoid(z) for z in _scores(X, b)]
        g = _gradient(X, y, probs)
        w = [q * (1.0 - q) for q in probs]
        H = [[sum(X[i][j] * X[i][k] * w[i] for i in range(n)) / n for k in range(p)] for j in range(p)]
        step = _solve(H, g)
        b = [bj - sj for bj, sj in zip(b, step)]
    return b
