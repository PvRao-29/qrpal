"""Risk parity (equal risk contributions) and risk budgeting, by Newton's method on a convex problem.

Wanted: w > 0, 1'w = 1, with w_i (S w)_i = b_i w' S w for every i (budgets b_i > 0, sum 1).
Reformulation: minimise f(y) = y' S y / 2 - sum_i b_i log y_i over y > 0. f is strictly convex (the log
barrier is strictly convex, y' S y convex) and tends to +infinity at the boundary and at infinity (S positive
definite, or singular only through copies of an asset). Its stationarity condition is (S y)_i = b_i / y_i, i.e.
y_i (S y)_i = b_i: multiplying by any c > 0 keeps the ratios y_i (S y)_i / (y' S y) = b_i / sum(b) = b_i. So
w = y / 1'y has exactly the required risk contributions, and it is unique.

Newton: gradient g = S y - b / y, Hessian H = S + diag(b / y^2) (positive definite). Solve H d = -g by Cholesky,
halve the step until y + t d > 0 and f decreases (Armijo); once the Newton decrement is small, take full steps
until the step is at rounding level.
Started at y_i = sqrt(b_i / S_ii); converges quadratically, typically in 5-10 steps.

Time O(k n^3) for k Newton steps, space O(n^2).
"""
import math


def _f(cov, b, y):
    n = len(y)
    q = sum(y[i] * cov[i][j] * y[j] for i in range(n) for j in range(n))
    return 0.5 * q - sum(bi * math.log(yi) for bi, yi in zip(b, y))


def _chol_solve(H, r):
    n = len(H)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = H[i][j] - sum(L[i][k] * L[j][k] for k in range(j))
            L[i][j] = math.sqrt(s) if i == j else s / L[j][j]
    z = [0.0] * n
    for i in range(n):
        z[i] = (r[i] - sum(L[i][k] * z[k] for k in range(i))) / L[i][i]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (z[i] - sum(L[k][i] * x[k] for k in range(i + 1, n))) / L[i][i]
    return x


def risk_budget_weights(cov, budgets):
    n = len(cov)
    tot = sum(budgets)
    b = [v / tot for v in budgets]
    y = [math.sqrt(b[i] / cov[i][i]) for i in range(n)]
    for _ in range(100):
        Sy = [sum(cov[i][j] * y[j] for j in range(n)) for i in range(n)]
        g = [Sy[i] - b[i] / y[i] for i in range(n)]
        H = [[cov[i][j] + (b[i] / y[i] ** 2 if i == j else 0.0) for j in range(n)] for i in range(n)]
        d = _chol_solve(H, [-v for v in g])
        dec = -sum(gi * di for gi, di in zip(g, d))          # Newton decrement squared
        if dec < 1e-6 and min(yi + di for yi, di in zip(y, d)) > 0:
            # quadratic convergence region: take the full step (an Armijo test would compare values of f that
            # agree to the last bit and stall); stop once the step is at rounding level
            y = [yi + di for yi, di in zip(y, d)]
            if max(abs(di) / yi for yi, di in zip(y, d)) < 1e-15:
                break
            continue
        t, f0 = 1.0, _f(cov, b, y)
        while t > 1e-12:
            yn = [yi + t * di for yi, di in zip(y, d)]
            if min(yn) > 0 and _f(cov, b, yn) <= f0 - 0.25 * t * dec:
                break
            t *= 0.5
        y = yn
    s = sum(y)
    return [v / s for v in y]


def equal_risk_contribution(cov):
    return risk_budget_weights(cov, [1.0] * len(cov))
