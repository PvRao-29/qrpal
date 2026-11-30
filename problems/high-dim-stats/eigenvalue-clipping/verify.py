"""Independent oracle for eigenvalue-clipping: no eigenvectors anywhere, 50-digit decimals.

- signal_count: Sylvester's law of inertia. The number of eigenvalues above the edge is N minus the number of
  negative pivots in an LDL' elimination of C - edge I. One elimination, no eigenvalues.
- clip_correlation: the projector onto the signal eigenspace is P = (I + sign(C - edge I)) / 2, with the matrix
  sign function from Newton's iteration S <- (S + S^-1) / 2. Then sum_{signal} lam_i q_i q_i' = C P, the noise
  average is (trace C - trace C P) / (N - trace P), B = C P + lbar (I - P), and R_ij = B_ij / sqrt(B_ii B_jj).
- clip_correlation_market: the largest eigenvalue by bisection on the same inertia count, then as above.

check(ref) tests properties of the reference: R is symmetric with a unit diagonal, positive semidefinite (a
Cholesky factorisation of R + 1e-9 I succeeds), and relabelling the assets relabels the answer."""
import math
import random
from decimal import Decimal as D, localcontext


def _d(x):
    return D(repr(float(x)))


def _below(A, lam):
    n = len(A)
    M = [[A[i][j] - (lam if i == j else 0) for j in range(n)] for i in range(n)]
    neg = 0
    for k in range(n):
        p = M[k][k]
        if p == 0:
            p = D("1e-45")
        if p < 0:
            neg += 1
        for i in range(k + 1, n):
            f = M[i][k] / p
            for j in range(k + 1, n):
                M[i][j] -= f * M[k][j]
    return neg


def _inv(M):
    n = len(M)
    G = [M[i][:] + [D(int(i == j)) for j in range(n)] for i in range(n)]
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
        if diff < D("1e-40"):
            break
    return S


def _edge(n, t, s2):
    return s2 * (1 + (D(n) / D(t)).sqrt()) ** 2


def _clip(A, edge):
    n = len(A)
    X = [[A[i][j] - (edge if i == j else 0) for j in range(n)] for i in range(n)]
    Sg = _sign(X)
    P = [[((1 if i == j else 0) + Sg[i][j]) / 2 for j in range(n)] for i in range(n)]
    trP = sum(P[i][i] for i in range(n))
    if abs(trP - n) < D("1e-20"):
        return [[float(v) for v in row] for row in A]
    CP = [[sum(A[i][k] * P[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
    trC, trCP = sum(A[i][i] for i in range(n)), sum(CP[i][i] for i in range(n))
    lbar = (trC - trCP) / (n - trP)
    B = [[CP[i][j] + lbar * ((1 if i == j else 0) - P[i][j]) for j in range(n)] for i in range(n)]
    B = [[(B[i][j] + B[j][i]) / 2 for j in range(n)] for i in range(n)]
    return [[float(B[i][j] / (B[i][i] * B[j][j]).sqrt()) for j in range(n)] for i in range(n)]


def signal_count(C, n_obs):
    with localcontext() as c:
        c.prec = 50
        A = [[_d(v) for v in row] for row in C]
        n = len(A)
        return n - _below(A, _edge(n, n_obs, D(1)))


def clip_correlation(C, n_obs):
    with localcontext() as c:
        c.prec = 50
        A = [[_d(v) for v in row] for row in C]
        return _clip(A, _edge(len(A), n_obs, D(1)))


def clip_correlation_market(C, n_obs):
    with localcontext() as c:
        c.prec = 50
        A = [[_d(v) for v in row] for row in C]
        n = len(A)
        lo, hi = D(0), max(sum(abs(v) for v in row) for row in A) + 1
        for _ in range(180):                         # largest eigenvalue: where the count below reaches n
            mid = (lo + hi) / 2
            if _below(A, mid) < n:
                lo = mid
            else:
                hi = mid
        lmax = (lo + hi) / 2
        return _clip(A, _edge(n, n_obs, 1 - lmax / n))


TOLERANCE = {"rtol": 1e-8, "atol": 1e-9}


def _sample_corr(rng, T, N):
    f = [[rng.gauss(0, 1) for _ in range(2)] for _ in range(T)]
    X = [[0.7 * f[t][0] + (0.5 * f[t][1] if j % 2 else 0) + rng.gauss(0, 1) for j in range(N)] for t in range(T)]
    m = [sum(X[t][j] for t in range(T)) / T for j in range(N)]
    Z = [[X[t][j] - m[j] for j in range(N)] for t in range(T)]
    s = [math.sqrt(sum(Z[t][j] ** 2 for t in range(T))) for j in range(N)]
    return [[sum(Z[t][i] * Z[t][j] for t in range(T)) / (s[i] * s[j]) for j in range(N)] for i in range(N)]


def _cholesky_ok(A):
    n = len(A)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = A[i][j] - sum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                if s <= 0:
                    return False
                L[i][i] = math.sqrt(s)
            else:
                L[i][j] = s / L[j][j]
    return True


def check(ref):
    rng = random.Random(1999)
    fails = []
    for trial in range(12):
        N, T = rng.randint(3, 9), rng.randint(4, 60)
        C = _sample_corr(rng, T, N)
        R = ref["clip_correlation"](C, T)
        if any(abs(R[i][i] - 1) > 1e-12 for i in range(N)):
            fails.append(f"diagonal not 1 (trial {trial})")
        if any(abs(R[i][j] - R[j][i]) > 1e-12 for i in range(N) for j in range(N)):
            fails.append(f"not symmetric (trial {trial})")
        if not _cholesky_ok([[R[i][j] + (1e-9 if i == j else 0) for j in range(N)] for i in range(N)]):
            fails.append(f"not positive semidefinite (trial {trial})")
        perm = list(range(N))
        rng.shuffle(perm)
        Rp = ref["clip_correlation"]([[C[perm[i]][perm[j]] for j in range(N)] for i in range(N)], T)
        if any(abs(Rp[i][j] - R[perm[i]][perm[j]]) > 1e-9 for i in range(N) for j in range(N)):
            fails.append(f"relabelling the assets does not relabel the answer (trial {trial})")
    return fails
