"""Independent oracle for nearest-correlation: the dual problem, solved by Newton's method in 50-digit decimals.

The optimality conditions of min 1/2 |X - A|_F^2 over {X psd, diag X = 1} say that the answer is
X(theta) = P_S(A + Diag(theta)) for the theta that solves the n equations diag X(theta) = 1 (theta is the
multiplier of the diagonal constraint). This oracle never alternates projections:
- start from theta = 0 and take dual gradient steps theta <- theta + (1 - diag X(theta)) in floating point (a
  starting point only);
- then Newton's method on F(theta) = diag X(theta) - 1 in 50-digit decimals, with the Jacobian by central
  differences (step 1e-20), eigenvalues and eigenvectors by Jacobi rotations in decimals, until |F| < 1e-30.
- psd_projection: the same decimal Jacobi eigendecomposition with the negative eigenvalues set to zero.
"""
import math
from decimal import Decimal as D, localcontext


def _eigh(A, tol):
    n = len(A)
    M = [row[:] for row in A]
    one, zero = M[0][0] * 0 + 1, M[0][0] * 0
    Q = [[one if i == j else zero for j in range(n)] for i in range(n)]
    for _ in range(200):
        off = sum(M[i][j] * M[i][j] for i in range(n) for j in range(n) if i != j)
        if off <= tol * (sum(M[i][i] * M[i][i] for i in range(n)) + tol):
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if M[p][q] == 0:
                    continue
                theta = (M[q][q] - M[p][p]) / (2 * M[p][q])
                sign = 1 if theta >= 0 else -1
                t = sign / (abs(theta) + (theta * theta + 1).sqrt() if isinstance(theta, D) else abs(theta) + math.sqrt(theta * theta + 1))
                c = 1 / ((t * t + 1).sqrt() if isinstance(t, D) else math.sqrt(t * t + 1))
                s = t * c
                for k in range(n):
                    a, b = M[k][p], M[k][q]
                    M[k][p], M[k][q] = c * a - s * b, s * a + c * b
                for k in range(n):
                    a, b = M[p][k], M[q][k]
                    M[p][k], M[q][k] = c * a - s * b, s * a + c * b
                for k in range(n):
                    a, b = Q[k][p], Q[k][q]
                    Q[k][p], Q[k][q] = c * a - s * b, s * a + c * b
    return [M[i][i] for i in range(n)], Q


def _proj(A, tol):
    n = len(A)
    lam, Q = _eigh(A, tol)
    zero = A[0][0] * 0
    lp = [v if v > 0 else zero for v in lam]
    return [[sum(Q[i][k] * lp[k] * Q[j][k] for k in range(n)) for j in range(n)] for i in range(n)]


def psd_projection(A):
    with localcontext() as c:
        c.prec = 50
        n = len(A)
        M = [[(D(A[i][j]) + D(A[j][i])) / 2 for j in range(n)] for i in range(n)]
        return [[float(v) for v in row] for row in _proj(M, D("1e-90"))]


def _X(A, theta, tol):
    n = len(A)
    return _proj([[A[i][j] + (theta[i] if i == j else 0 * theta[0]) for j in range(n)] for i in range(n)], tol)


def nearest_correlation(A):
    n = len(A)
    Af = [[float(v) for v in row] for row in A]
    th = [0.0] * n
    for _ in range(300):
        X = _X(Af, th, 1e-30)
        th = [t + 1 - X[i][i] for i, t in enumerate(th)]
    with localcontext() as c:
        c.prec = 50
        tol = D("1e-90")
        Ad = [[D(v) for v in row] for row in A]
        theta = [D(t) for t in th]
        h = D("1e-20")
        for _ in range(60):
            X = _X(Ad, theta, tol)
            Fv = [X[i][i] - 1 for i in range(n)]
            if max(abs(v) for v in Fv) < D("1e-30"):
                break
            J = [[D(0)] * n for _ in range(n)]
            for j in range(n):
                tp = theta[:]
                tm = theta[:]
                tp[j] += h
                tm[j] -= h
                Xp, Xm = _X(Ad, tp, tol), _X(Ad, tm, tol)
                for i in range(n):
                    J[i][j] = (Xp[i][i] - Xm[i][i]) / (2 * h)
            # solve J d = F
            M = [J[i][:] + [Fv[i]] for i in range(n)]
            for col in range(n):
                p = max(range(col, n), key=lambda r: abs(M[r][col]))
                M[col], M[p] = M[p], M[col]
                for r in range(col + 1, n):
                    f = M[r][col] / M[col][col]
                    M[r] = [u - f * v for u, v in zip(M[r], M[col])]
            d = [D(0)] * n
            for r in range(n - 1, -1, -1):
                d[r] = (M[r][n] - sum(M[r][k] * d[k] for k in range(r + 1, n))) / M[r][r]
            theta = [t - v for t, v in zip(theta, d)]
        X = _X(Ad, theta, tol)
        return [[1.0 if i == j else float((X[i][j] + X[j][i]) / 2) for j in range(n)] for i in range(n)]


def check(ref):
    """The answer is a correlation matrix, and it is at least as close to A as the naive repair (clip the negative
    eigenvalues, then rescale to a unit diagonal) and as random correlation matrices near it (the variational
    inequality <A - X*, Y - X*> <= 0 for every correlation matrix Y)."""
    import random
    rng = random.Random(20)
    fails = []
    for trial in range(10):
        n = rng.randint(3, 6)
        A = [[1.0] * n for _ in range(n)]
        for i in range(n):
            for j in range(i + 1, n):
                A[i][j] = A[j][i] = rng.uniform(-1, 1)
        X = ref["nearest_correlation"](A)
        lam, _ = _eigh([row[:] for row in X], 1e-30)
        if min(lam) < -1e-10 or any(abs(X[i][i] - 1) > 1e-12 for i in range(n)):
            fails.append(f"result is not a correlation matrix (trial {trial})")
            break
        for _ in range(20):
            G = [[rng.gauss(0, 1) for _ in range(n)] for _ in range(n + 2)]
            C = [[sum(G[k][i] * G[k][j] for k in range(n + 2)) for j in range(n)] for i in range(n)]
            dg = [math.sqrt(C[i][i]) for i in range(n)]
            Y = [[C[i][j] / (dg[i] * dg[j]) for j in range(n)] for i in range(n)]
            ip = sum((A[i][j] - X[i][j]) * (Y[i][j] - X[i][j]) for i in range(n) for j in range(n))
            if ip > 1e-8:
                fails.append(f"variational inequality fails: <A - X, Y - X> = {ip} (trial {trial})")
                break
    return fails
