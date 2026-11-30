"""Maximum diversification portfolio (long-only), via minimum variance on the correlation matrix.

DR(w) = sigma'w / sqrt(w' S w), sigma_i = sqrt(S_ii). For w >= 0, w != 0, put y_i = sigma_i w_i / (sigma'w): then
y >= 0, 1'y = 1 and w' S w / (sigma'w)^2 = y' C y with C the correlation matrix. So maximising DR over the
long-only portfolios is minimising y' C y over the simplex: the long-only minimum-variance portfolio of
assets that all have unit volatility. Undo the change of variable: w_i proportional to y_i / sigma_i.

KKT of min y'Cy on the simplex: (C y)_i = y'Cy for held assets, >= y'Cy for the others. Since
(C y)_i / sqrt(y'Cy) is the correlation of asset i with the portfolio, every held asset has the same correlation
with it, rho = sqrt(y'Cy) = 1/DR, and no asset left out has a lower one.

The QP is solved by a primal active-set method (as for long-only mean-variance with mu = 0). Time O(k n^3).
"""
import math


def _solve(M, b):
    n = len(M)
    G = [list(M[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(G[r][c]))
        G[c], G[p] = G[p], G[c]
        for r in range(c + 1, n):
            f = G[r][c] / G[c][c]
            for k in range(c, n + 1):
                G[r][k] -= f * G[c][k]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (G[i][n] - sum(G[i][k] * x[k] for k in range(i + 1, n))) / G[i][i]
    return x


def _min_var_simplex(C):
    """argmin y'Cy over y >= 0, 1'y = 1 by a primal active set, starting from the vertex of the first asset."""
    n = len(C)
    y = [0.0] * n
    y[0] = 1.0
    zero = set(range(1, n))
    for _ in range(50 * n + 50):
        free = [i for i in range(n) if i not in zero]
        k = len(free)
        M = [[C[i][j] for j in free] + [1.0] for i in free] + [[1.0] * k + [0.0]]
        sol = _solve(M, [0.0] * k + [1.0])
        x = [0.0] * n
        for idx, i in enumerate(free):
            x[i] = sol[idx]
        if all(x[i] >= 0 for i in free):
            y = x
            Cy = [sum(C[i][j] * y[j] for j in range(n)) for i in range(n)]
            q = sum(y[i] * Cy[i] for i in range(n))
            v = {i: Cy[i] - q for i in zero}            # multiplier of y_i >= 0 (up to the factor 2)
            worst = min(sorted(zero), key=lambda i: v[i], default=None)
            if worst is None or v[worst] >= -1e-14:
                return y
            zero.discard(worst)
            continue
        step, block = 1.0, None
        for i in free:
            d = x[i] - y[i]
            if d < 0 and -y[i] / d < step:
                step, block = -y[i] / d, i
        y = [y[i] + step * (x[i] - y[i]) for i in range(n)]
        y[block] = 0.0
        zero.add(block)
    raise RuntimeError("active set did not terminate")


def max_diversification(cov):
    n = len(cov)
    s = [math.sqrt(cov[i][i]) for i in range(n)]
    C = [[cov[i][j] / (s[i] * s[j]) for j in range(n)] for i in range(n)]
    y = _min_var_simplex(C)
    w = [max(y[i], 0.0) / s[i] for i in range(n)]
    tot = sum(w)
    return [v / tot for v in w]


def diversification_ratio(weights, cov):
    n = len(weights)
    var = sum(weights[i] * cov[i][j] * weights[j] for i in range(n) for j in range(n))
    bound = sum(abs(weights[i]) * math.sqrt(cov[i][i]) for i in range(n)) ** 2
    if var <= 1e-14 * bound:
        return None
    return sum(weights[i] * math.sqrt(cov[i][i]) for i in range(n)) / math.sqrt(var)


def portfolio_correlations(weights, cov):
    n = len(weights)
    u = [sum(cov[i][j] * weights[j] for j in range(n)) for i in range(n)]
    var = sum(weights[i] * u[i] for i in range(n))
    bound = sum(abs(weights[i]) * math.sqrt(cov[i][i]) for i in range(n)) ** 2
    if var <= 1e-14 * bound:
        return None
    return [u[i] / math.sqrt(cov[i][i] * var) for i in range(n)]
