def heavy_ball(X: list, y: list, lr: float, beta: float, steps: int) -> list:
    """Coefficients after exactly `steps` heavy-ball steps on ||y - X b||^2 / (2n):
    v <- beta * v - lr * gradient(b), then b <- b + v, starting from b = 0, v = 0."""
    pass


def optimal_heavy_ball(mu: float, L: float) -> list:
    """Follow-up: [lr, beta, rate] minimising the worst-case asymptotic rate over Hessian eigenvalues in [mu, L]."""
    pass


def gd_vs_momentum_steps(mu: float, L: float, eps: float) -> list:
    """Follow-up: [steps for gradient descent, steps for heavy ball] to shrink the error by a factor eps,
    each method at its own best settings (real numbers, not rounded)."""
    pass
