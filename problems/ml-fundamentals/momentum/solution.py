"""Heavy-ball momentum on a quadratic, and why it turns kappa into sqrt(kappa).

The iteration. f(b) = ||y - X b||^2 / (2n) has gradient g(b) = X'(X b - y) / n and Hessian H = X'X / n.
One step:  v <- beta v - lr g(b),  b <- b + v.  Since v_k = b_k - b_{k-1}, this is the two-term recurrence

    b_{k+1} = b_k - lr g(b_k) + beta (b_k - b_{k-1}).

One eigen-direction. With e_k the error along an eigenvector of H with eigenvalue lam (g = H e):

    e_{k+1} = (1 + beta - lr lam) e_k - beta e_{k-1},      characteristic polynomial z^2 - (1 + beta - lr lam) z + beta.

The product of the two roots is beta. If the roots are complex they are conjugates, so both have modulus
sqrt(beta), whatever lam is. If they are real and distinct, the larger one exceeds sqrt(beta). The roots are
complex (or equal) exactly when (1 + beta - lr lam)^2 <= 4 beta, i.e.

    (1 - sqrt(beta))^2 <= lr lam <= (1 + sqrt(beta))^2.

Best parameters. The worst rate over lam in [mu, L] is at least sqrt(beta), with equality iff the whole
interval fits in that band: lr mu >= (1 - sqrt(beta))^2 and lr L <= (1 + sqrt(beta))^2. Such an lr exists iff
(1 + sqrt(beta)) / (1 - sqrt(beta)) >= sqrt(kappa). The smallest beta makes both ends tight:

    sqrt(beta) = (sqrt(kappa) - 1) / (sqrt(kappa) + 1),     lr = 4 / (sqrt(L) + sqrt(mu))^2,     rate = sqrt(beta).

Plain gradient descent multiplies the error along lam by 1 - lr lam; the worst case over [mu, L] is smallest at
lr = 2 / (mu + L), where it equals (kappa - 1) / (kappa + 1).

Steps to shrink the error by eps at rate r: r^k = eps, so k = ln(eps) / ln(r). For large kappa that is about
(kappa / 2) ln(1/eps) for gradient descent and (sqrt(kappa) / 2) ln(1/eps) with momentum.

Time O(steps * n * p) for the iteration, O(1) for the formulas.
"""
import math


def heavy_ball(X: list, y: list, lr: float, beta: float, steps: int) -> list:
    n, p = len(X), len(X[0])
    b = [0.0] * p
    v = [0.0] * p
    for _ in range(steps):
        resid = [sum(x * bj for x, bj in zip(row, b)) - yi for row, yi in zip(X, y)]
        grad = [sum(X[i][j] * resid[i] for i in range(n)) / n for j in range(p)]
        v = [beta * vj - lr * gj for vj, gj in zip(v, grad)]
        b = [bj + vj for bj, vj in zip(b, v)]
    return b


def _rates(mu, L):
    """(gradient-descent rate, heavy-ball rate) at each method's best settings."""
    kappa = L / mu
    root = math.sqrt(kappa)
    return (kappa - 1.0) / (kappa + 1.0), (root - 1.0) / (root + 1.0)


def optimal_heavy_ball(mu: float, L: float) -> list:
    rate = _rates(mu, L)[1]
    lr = 4.0 / (math.sqrt(L) + math.sqrt(mu)) ** 2
    return [lr, rate * rate, rate]


def gd_vs_momentum_steps(mu: float, L: float, eps: float) -> list:
    gd, hb = _rates(mu, L)
    return [math.log(eps) / math.log(gd), math.log(eps) / math.log(hb)]
