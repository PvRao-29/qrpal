"""Independent oracle for bfgs.

- bfgs_update: through the Hessian approximation instead of its inverse. Invert H exactly (fractions), apply the
  direct BFGS update B_new = B - B s s^T B / (s^T B s) + y y^T / (y^T s), and invert back. Equal to the
  inverse update by the Sherman-Morrison-Woodbury identity, but computed along a different path.
- bfgs_minimise: the minimiser from the optimality condition, not by BFGS. Quadratic: solve A x = b exactly
  (fractions). Rosenbrock: (a, a^2), where both terms vanish. Logistic: Newton's method with the exact Hessian
  X^T diag(p (1 - p)) X + lam I in 40-digit decimals, started at 0, run to a gradient below 1e-30.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as Fr


def _inv(M):
    n = len(M)
    A = [[Fr(v) for v in row] + [Fr(int(i == j)) for j in range(n)] for i, row in enumerate(M)]
    for c in range(n):
        p = next(r for r in range(c, n) if A[r][c] != 0)
        A[c], A[p] = A[p], A[c]
        pv = A[c][c]
        A[c] = [v / pv for v in A[c]]
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = A[r][c]
                A[r] = [u - f * v for u, v in zip(A[r], A[c])]
    return [row[n:] for row in A]


def bfgs_update(H, s, y):
    S, Y = [Fr(v) for v in s], [Fr(v) for v in y]
    ys = sum(a * b for a, b in zip(Y, S))
    if ys <= 0:
        return None
    n = len(S)
    B = _inv(H)
    Bs = [sum(B[i][j] * S[j] for j in range(n)) for i in range(n)]
    sBs = sum(a * b for a, b in zip(S, Bs))
    Bn = [[B[i][j] - Bs[i] * Bs[j] / sBs + Y[i] * Y[j] / ys for j in range(n)] for i in range(n)]
    return [[float(v) for v in row] for row in _inv(Bn)]


def _solve_d(M, v):
    n = len(v)
    A = [row[:] + [b] for row, b in zip(M, v)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(A[r][c]))
        A[c], A[p] = A[p], A[c]
        for r in range(c + 1, n):
            f = A[r][c] / A[c][c]
            A[r] = [u - f * w for u, w in zip(A[r], A[c])]
    x = [D(0)] * n
    for r in range(n - 1, -1, -1):
        x[r] = (A[r][n] - sum(A[r][k] * x[k] for k in range(r + 1, n))) / A[r][r]
    return x


def bfgs_minimise(problem, x0):
    kind = problem["kind"]
    if kind == "quadratic":
        A, b = problem["A"], problem["b"]
        Ai = _inv(A)
        return [float(sum(Ai[i][j] * Fr(b[j]) for j in range(len(b)))) for i in range(len(b))]
    if kind == "rosenbrock":
        a = Fr(problem["a"])
        return [float(a), float(a * a)]
    with localcontext() as ctx:
        ctx.prec = 40
        X = [[D(v) for v in row] for row in problem["X"]]
        Y = [D(v) for v in problem["y"]]
        lam = D(problem["lam"])
        n = len(X[0])
        w = [D(0)] * n
        for _ in range(200):
            g = [lam * v for v in w]
            Hm = [[lam if i == j else D(0) for j in range(n)] for i in range(n)]
            for row, yi in zip(X, Y):
                z = sum(a * v for a, v in zip(row, w))
                p = 1 / (1 + (-z).exp())
                for i in range(n):
                    g[i] += (p - yi) * row[i]
                    for j in range(n):
                        Hm[i][j] += p * (1 - p) * row[i] * row[j]
            if max(abs(v) for v in g) < D("1e-30"):
                break
            step = _solve_d(Hm, g)
            w = [a - b for a, b in zip(w, step)]
        return [float(v) for v in w]


def check(ref):
    """The update satisfies the secant condition H_new y = s and stays symmetric."""
    import random
    rng = random.Random(18)
    fails = []
    for _ in range(50):
        n = rng.randint(1, 6)
        L = [[rng.uniform(-1, 1) if j <= i else 0.0 for j in range(n)] for i in range(n)]
        H = [[sum(L[i][k] * L[j][k] for k in range(n)) + (1.0 if i == j else 0.0) for j in range(n)] for i in range(n)]
        s = [rng.uniform(-1, 1) for _ in range(n)]
        y = [v + rng.uniform(-0.3, 0.3) for v in s]
        if sum(a * b for a, b in zip(s, y)) <= 1e-3:
            continue
        Hn = ref["bfgs_update"](H, s, y)
        Hy = [sum(Hn[i][j] * y[j] for j in range(n)) for i in range(n)]
        if any(abs(a - b) > 1e-9 * (1 + abs(b)) for a, b in zip(Hy, s)):
            fails.append("the updated H does not map y to s")
            break
        if any(abs(Hn[i][j] - Hn[j][i]) > 1e-12 for i in range(n) for j in range(n)):
            fails.append("the updated H is not symmetric")
            break
    return fails
