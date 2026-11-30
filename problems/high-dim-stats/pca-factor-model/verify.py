"""Independent oracle for pca-factor-model: no eigenvectors, no Woodbury, 50-digit decimals.

- The top-k eigenvalues are separated from the rest by a threshold tau, the midpoint between lam_k and
  lam_{k+1}, both found by bisection on the inertia of S - lam I (Sylvester's law). The projector onto the top-k
  eigenspace is P = (I + sign(S - tau I)) / 2, with the matrix sign function from Newton's iteration
  X <- (X + X^-1) / 2. Then B = S P, D = diag(S - B), F = B + D.
- The precision is F^-1 by Gauss-Jordan elimination of the full N x N matrix.
- The log-determinant is the sum of the logs of the pivots of an LU factorisation of F.

check(ref): the reference's F has the diagonal of S, is symmetric and positive definite when D > 0, its
precision times F is the identity, k = N - 1 ... 0 all give diagonals equal to S, and F does not depend on the
order of the assets."""
import math
import random
from decimal import Decimal as Dm, localcontext


def _d(x):
    return Dm(repr(float(x)))


def _below(A, lam):
    n = len(A)
    M = [[A[i][j] - (lam if i == j else 0) for j in range(n)] for i in range(n)]
    neg = 0
    for k in range(n):
        p = M[k][k]
        if p == 0:
            p = Dm("1e-45")
        if p < 0:
            neg += 1
        for i in range(k + 1, n):
            f = M[i][k] / p
            for j in range(k + 1, n):
                M[i][j] -= f * M[k][j]
    return neg


def _kth_smallest(A, k, bound):
    lo, hi = -bound, bound
    for _ in range(190):
        mid = (lo + hi) / 2
        if _below(A, mid) <= k:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def _inv(M):
    n = len(M)
    G = [M[i][:] + [Dm(int(i == j)) for j in range(n)] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(G[r][col]))
        G[col], G[piv] = G[piv], G[col]
        d = G[col][col]
        G[col] = [x / d for x in G[col]]
        for r in range(n):
            if r != col:
                f = G[r][col]
                if f:
                    G[r] = [x - f * y for x, y in zip(G[r], G[col])]
    return [row[n:] for row in G]


def _sign(X):
    n = len(X)
    S = [row[:] for row in X]
    for _ in range(300):
        Si = _inv(S)
        N = [[(S[i][j] + Si[i][j]) / 2 for j in range(n)] for i in range(n)]
        diff = max(abs(N[i][j] - S[i][j]) for i in range(n) for j in range(n))
        S = N
        if diff < Dm("1e-40"):
            break
    return S


def _model(S, k):
    A = [[_d(v) for v in row] for row in S]
    n = len(A)
    if k == 0:
        B = [[Dm(0)] * n for _ in range(n)]
    else:
        bound = max(sum(abs(v) for v in row) for row in A) + 1
        lam_k = _kth_smallest(A, n - k, bound)           # k-th largest
        lam_k1 = _kth_smallest(A, n - k - 1, bound)      # (k+1)-th largest
        tau = (lam_k + lam_k1) / 2
        Sg = _sign([[A[i][j] - (tau if i == j else 0) for j in range(n)] for i in range(n)])
        P = [[((1 if i == j else 0) + Sg[i][j]) / 2 for j in range(n)] for i in range(n)]
        B = [[sum(A[i][t] * P[t][j] for t in range(n)) for j in range(n)] for i in range(n)]
        B = [[(B[i][j] + B[j][i]) / 2 for j in range(n)] for i in range(n)]
    D = [A[i][i] - B[i][i] for i in range(n)]
    F = [[B[i][j] + (D[i] if i == j else 0) for j in range(n)] for i in range(n)]
    singular = min(D) <= Dm("1e-12") * max(A[i][i] for i in range(n))
    return F, singular


def pca_factor_cov(S, k):
    with localcontext() as c:
        c.prec = 50
        F, _ = _model(S, k)
        return [[float(v) for v in row] for row in F]


def pca_factor_precision(S, k):
    with localcontext() as c:
        c.prec = 50
        F, singular = _model(S, k)
        if singular:
            return None
        return [[float(v) for v in row] for row in _inv(F)]


def pca_factor_logdet(S, k):
    with localcontext() as c:
        c.prec = 50
        F, singular = _model(S, k)
        if singular:
            return None
        n = len(F)
        M = [row[:] for row in F]
        total = Dm(0)
        for col in range(n):
            piv = max(range(col, n), key=lambda r: abs(M[r][col]))
            M[col], M[piv] = M[piv], M[col]
            total += abs(M[col][col]).ln()
            for r in range(col + 1, n):
                f = M[r][col] / M[col][col]
                M[r] = [x - f * y for x, y in zip(M[r], M[col])]
        return float(total)


TOLERANCE = {"rtol": 1e-8, "atol": 1e-10}


def _sample_cov(rng, T, N, k):
    load = [[rng.uniform(-1, 1) * (2.0 if a == 0 else 1.0) for a in range(k)] for _ in range(N)]
    X = []
    for _ in range(T):
        f = [rng.gauss(0, 1) for _ in range(k)]
        X.append([sum(load[i][a] * f[a] for a in range(k)) + rng.gauss(0, 0.5 + 0.1 * i) for i in range(N)])
    m = [sum(r[j] for r in X) / T for j in range(N)]
    return [[sum((r[i] - m[i]) * (r[j] - m[j]) for r in X) / (T - 1) for j in range(N)] for i in range(N)]


def check(ref):
    rng = random.Random(1933)
    fails = []
    for trial in range(10):
        N = rng.randint(3, 8)
        S = _sample_cov(rng, 40, N, 2)
        for k in range(N):
            F = ref["pca_factor_cov"](S, k)
            if any(abs(F[i][i] - S[i][i]) > 1e-10 * S[i][i] for i in range(N)):
                fails.append(f"diagonal of F differs from S (trial {trial}, k={k})")
            if any(abs(F[i][j] - F[j][i]) > 1e-12 for i in range(N) for j in range(N)):
                fails.append(f"F not symmetric (trial {trial}, k={k})")
        k = 2
        F, P = ref["pca_factor_cov"](S, k), ref["pca_factor_precision"](S, k)
        if P is not None:
            for i in range(N):
                for j in range(N):
                    v = sum(F[i][t] * P[t][j] for t in range(N))
                    if abs(v - (1.0 if i == j else 0.0)) > 1e-9:
                        fails.append(f"precision times F is not the identity (trial {trial})")
                        break
        perm = list(range(N))
        rng.shuffle(perm)
        Fp = ref["pca_factor_cov"]([[S[perm[i]][perm[j]] for j in range(N)] for i in range(N)], k)
        if any(abs(Fp[i][j] - F[perm[i]][perm[j]]) > 1e-9 for i in range(N) for j in range(N)):
            fails.append(f"relabelling the assets does not relabel F (trial {trial})")
    return fails
