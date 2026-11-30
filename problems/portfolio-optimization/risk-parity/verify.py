"""Independent oracle for risk-parity: cyclical coordinate descent instead of Newton.

The same convex function f(y) = y'Sy/2 - sum b_i log y_i is minimised one coordinate at a time. With the other
coordinates fixed, the minimiser in y_i solves S_ii y_i^2 + c_i y_i - b_i = 0, c_i = sum_{j != i} S_ij y_j,
whose positive root is (-c_i + sqrt(c_i^2 + 4 S_ii b_i)) / (2 S_ii) (computed in the cancellation-free form
2 b_i / (c_i + sqrt(c_i^2 + 4 S_ii b_i)) when c_i > 0). Sweeps repeat until no coordinate moves by more than
1e-15 relative. Coordinate descent converges for a smooth strictly convex function (it decreases f
monotonically); no matrix is factored and no step size is chosen.

check(ref) verifies the defining equations on random covariances: positive weights summing to one whose
percent risk contributions equal the budgets to 1e-10."""
import math
import random


def risk_budget_weights(cov, budgets):
    n = len(cov)
    tot = sum(budgets)
    b = [v / tot for v in budgets]
    y = [1.0 / math.sqrt(cov[i][i] * n) for i in range(n)]
    for sweep in range(2_000_000):
        move = 0.0
        for i in range(n):
            c = sum(cov[i][j] * y[j] for j in range(n) if j != i)
            disc = math.sqrt(c * c + 4 * cov[i][i] * b[i])
            new = 2 * b[i] / (c + disc) if c > 0 else (disc - c) / (2 * cov[i][i])
            move = max(move, abs(new - y[i]) / new)
            y[i] = new
        if move < 1e-15:
            break
    s = sum(y)
    return [v / s for v in y]


def equal_risk_contribution(cov):
    return risk_budget_weights(cov, [1.0] * len(cov))


def check(ref):
    rng = random.Random(21)
    fails = []
    for trial in range(30):
        n = rng.randint(1, 9)
        A = [[rng.gauss(0, 0.2) for _ in range(n)] for _ in range(n + 2)]
        cov = [[sum(A[k][i] * A[k][j] for k in range(n + 2)) for j in range(n)] for i in range(n)]
        b = [rng.uniform(0.1, 1) for _ in range(n)]
        w = ref["risk_budget_weights"](cov, b)
        u = [sum(cov[i][j] * w[j] for j in range(n)) for i in range(n)]
        var = sum(w[i] * u[i] for i in range(n))
        if min(w) <= 0 or not math.isclose(sum(w), 1.0, rel_tol=1e-12):
            fails.append(f"trial {trial}: weights not positive or not fully invested")
        for i in range(n):
            if not math.isclose(w[i] * u[i] / var, b[i] / sum(b), rel_tol=1e-10):
                fails.append(f"trial {trial}: asset {i} carries {w[i] * u[i] / var}, budget {b[i] / sum(b)}")
                break
    return fails
