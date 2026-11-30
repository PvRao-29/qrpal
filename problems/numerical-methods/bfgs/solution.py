"""BFGS with a backtracking (Armijo) line search.

Quasi-Newton idea: keep an approximation H of the inverse Hessian, step along p = -H g, and after each step
update H so that it maps the observed gradient change y = g_new - g to the step s = x_new - x (the secant
condition H_new y = s), while staying symmetric positive definite and changing as little as possible:
    rho = 1 / (y . s),   H_new = (I - rho s y^T) H (I - rho y s^T) + rho s s^T.
This needs y . s > 0 (curvature condition); otherwise skip the update. Expanded, with Hy = H y:
    H_new = H - rho (s Hy^T + Hy s^T) + (rho^2 y.Hy + rho) s s^T,   O(n^2).

Line search: start at t = 1 (the quasi-Newton step is well scaled, so t = 1 is accepted near the solution and
superlinear convergence follows), halve until f(x + t p) <= f(x) + 1e-4 t g . p. Close to the minimum, f is
flat to rounding error and that test is noise, so a step that leaves f unchanged to 13 digits and shrinks the
gradient is accepted too; without this, the iteration stalls about sqrt(u) away from the minimiser. Before the first update, H = I
is rescaled by (y.s)/(y.y) so the first steps have the right size.

Objectives: quadratic 0.5 x^T A x - b^T x; 2-D Rosenbrock (a - x)^2 + b (y - x^2)^2; ridge-penalised logistic
loss sum log(1 + e^{z_i}) - y_i z_i + lam/2 |w|^2 with z = X w, log(1 + e^z) and the sigmoid computed stably.

Time O(n^2) per iteration plus the cost of f and its gradient.
"""
import math


def bfgs_update(H: list, s: list, y: list) -> list:
    ys = sum(a * b for a, b in zip(y, s))
    if ys <= 0:
        return None
    n, rho = len(s), 1.0 / ys
    Hy = [sum(H[i][j] * y[j] for j in range(n)) for i in range(n)]
    yHy = sum(a * b for a, b in zip(y, Hy))
    c = rho * rho * yHy + rho
    return [[H[i][j] - rho * (s[i] * Hy[j] + Hy[i] * s[j]) + c * s[i] * s[j] for j in range(n)] for i in range(n)]


def _softplus(z):
    return z + math.log1p(math.exp(-z)) if z > 0 else math.log1p(math.exp(z))


def _sigmoid(z):
    return 1.0 / (1.0 + math.exp(-z)) if z >= 0 else math.exp(z) / (1.0 + math.exp(z))


def _objective(problem):
    kind = problem["kind"]
    if kind == "quadratic":
        A, b = problem["A"], problem["b"]
        n = len(b)

        def fg(x):
            Ax = [sum(A[i][j] * x[j] for j in range(n)) for i in range(n)]
            return (0.5 * sum(a * v for a, v in zip(x, Ax)) - sum(a * v for a, v in zip(b, x)),
                    [u - v for u, v in zip(Ax, b)])
        return fg
    if kind == "rosenbrock":
        a, bb = problem["a"], problem["b"]

        def fg(x):
            u, v = x
            r = v - u * u
            return (a - u) ** 2 + bb * r * r, [-2 * (a - u) - 4 * bb * u * r, 2 * bb * r]
        return fg
    X, Y, lam = problem["X"], problem["y"], problem["lam"]

    def fg(w):
        f = 0.5 * lam * sum(v * v for v in w)
        g = [lam * v for v in w]
        for row, yi in zip(X, Y):
            z = sum(a * v for a, v in zip(row, w))
            f += _softplus(z) - yi * z
            r = _sigmoid(z) - yi
            for j, a in enumerate(row):
                g[j] += r * a
        return f, g
    return fg


def bfgs_minimise(problem: dict, x0: list) -> list:
    fg = _objective(problem)
    x = [float(v) for v in x0]
    n = len(x)
    f, g = fg(x)
    g0 = max(1.0, max(abs(v) for v in g))
    H = [[float(i == j) for j in range(n)] for i in range(n)]
    first = True
    for _ in range(2000):
        if max(abs(v) for v in g) <= 1e-12 * g0:
            break
        p = [-sum(H[i][j] * g[j] for j in range(n)) for i in range(n)]
        slope = sum(a * b for a, b in zip(g, p))
        if slope >= 0:                                   # not a descent direction: reset
            H = [[float(i == j) for j in range(n)] for i in range(n)]
            p, slope = [-v for v in g], -sum(v * v for v in g)
        gnorm = max(abs(v) for v in g)
        t = 1.0
        while True:
            xn = [a + t * b for a, b in zip(x, p)]
            fn_, gn = fg(xn)
            if fn_ <= f + 1e-4 * t * slope:
                break
            # near the minimum f is flat to rounding (|f_new - f| ~ u |f|) and Armijo cannot be tested; the
            # gradient still can, so accept a step that shrinks it
            if abs(fn_ - f) <= 1e-13 * max(1.0, abs(f)) and max(abs(v) for v in gn) < gnorm:
                break
            t /= 2
            if t < 1e-12:
                break
        if t < 1e-12:                                    # no acceptable step left in floating point
            break
        s = [a - b for a, b in zip(xn, x)]
        y = [a - b for a, b in zip(gn, g)]
        ys = sum(a * b for a, b in zip(y, s))
        if ys > 0:
            if first:
                gamma = ys / sum(v * v for v in y)
                H = [[gamma * float(i == j) for j in range(n)] for i in range(n)]
                first = False
            H = bfgs_update(H, s, y)
        x, f, g = xn, fn_, gn
    return x
