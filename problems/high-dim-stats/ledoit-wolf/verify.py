"""Independent oracle for ledoit-wolf, in exact rational arithmetic (inputs read as the decimals they are written
as), by algebraically different routes than the reference:

- S from raw cross products: S = (1/T) sum_t x_t x_t' - xbar xbar' (no centred data);
- d2 by Pythagoras: ||S - m I||^2 = ||S||^2 - m^2, with ||A||^2 = trace(A A') / N;
- bb2 by the shortcut (1/T^2) (sum_t ||y_t||^4 / N - T ||S||^2), exact, so its cancellation is harmless;
- the condition number from the extreme eigenvalues of the oracle's own Sigma_hat, found by bisection on the
  inertia of Sigma_hat - lam I (Sylvester's law; 50-digit decimals), not from the eigenvalues of S.

check(ref) tests invariances of the estimator on the reference: an orthogonal change of variables (the target
m I is rotation invariant, so Sigma_hat(XQ) = Q' Sigma_hat(X) Q and delta is unchanged), shifting a column,
reordering rows, scaling the data (delta unchanged, Sigma_hat times c^2), trace(Sigma_hat) = trace(S), and
0 <= delta <= 1."""
import math
import random
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _q(v):
    return F(repr(float(v))) if isinstance(v, float) else F(v)


def _parts(X):
    Xq = [[_q(v) for v in row] for row in X]
    T, N = len(Xq), len(Xq[0])
    mean = [sum(r[j] for r in Xq) / T for j in range(N)]
    S = [[sum(r[i] * r[j] for r in Xq) / T - mean[i] * mean[j] for j in range(N)] for i in range(N)]
    m = sum(S[i][i] for i in range(N)) / N
    normS2 = sum(S[i][j] ** 2 for i in range(N) for j in range(N)) / N
    d2 = normS2 - m * m
    four = sum(sum((r[j] - mean[j]) ** 2 for j in range(N)) ** 2 for r in Xq) / N
    bb2 = (four - T * normS2) / (T * T)
    b2 = min(bb2, d2)
    delta = F(0) if b2 == 0 else b2 / d2
    Sig = [[(1 - delta) * S[i][j] + (delta * m if i == j else 0) for j in range(N)] for i in range(N)]
    return Sig, delta


def lw_shrinkage(X):
    return float(_parts(X)[1])


def lw_covariance(X):
    return [[float(v) for v in row] for row in _parts(X)[0]]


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


def _kth(A, k, bound):
    lo, hi = -bound, bound
    for _ in range(200):
        mid = (lo + hi) / 2
        if _below(A, mid) <= k:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def lw_condition_number(X):
    Sig, _ = _parts(X)
    with localcontext() as c:
        c.prec = 50
        A = [[D(v.numerator) / D(v.denominator) for v in row] for row in Sig]
        n = len(A)
        bound = max(sum(abs(v) for v in row) for row in A) + 1
        lo, hi = _kth(A, 0, bound), _kth(A, n - 1, bound)
        if hi <= 0 or lo <= D("1e-12") * hi:
            return None
        return float(hi / lo)


def _close(a, b, tol=1e-8):
    if isinstance(a, list):
        return all(_close(u, v, tol) for u, v in zip(a, b))
    return math.isclose(a, b, rel_tol=tol, abs_tol=1e-11)


def _rotation(rng, n):
    Q = []
    while len(Q) < n:
        v = [rng.gauss(0, 1) for _ in range(n)]
        for _ in range(2):
            for q in Q:
                d = sum(a * b for a, b in zip(v, q))
                v = [a - d * b for a, b in zip(v, q)]
        s = math.sqrt(sum(a * a for a in v))
        if s > 0.1:
            Q.append([a / s for a in v])
    return [[Q[j][i] for j in range(n)] for i in range(n)]          # columns are the q's


def check(ref):
    rng = random.Random(2004)
    fails = []
    for trial in range(15):
        T, N = rng.randint(3, 12), rng.randint(2, 7)
        X = [[rng.gauss(0, 1) + (0.5 * j if trial % 2 else 0) for j in range(N)] for _ in range(T)]
        d0, S0 = ref["lw_shrinkage"](X), ref["lw_covariance"](X)
        if not (-1e-12 <= d0 <= 1 + 1e-12):
            fails.append(f"delta = {d0} outside [0, 1] (trial {trial})")
        Q = _rotation(rng, N)
        XQ = [[sum(r[k] * Q[k][j] for k in range(N)) for j in range(N)] for r in X]
        rot = [[sum(Q[a][i] * S0[a][b] * Q[b][j] for a in range(N) for b in range(N)) for j in range(N)] for i in range(N)]
        if not (_close(ref["lw_shrinkage"](XQ), d0) and _close(ref["lw_covariance"](XQ), rot)):
            fails.append(f"not equivariant under a rotation of the variables (trial {trial})")
        shifted = [[v + (3.0 if j == 0 else 0.0) for j, v in enumerate(r)] for r in X]
        if not _close(ref["lw_covariance"](shifted), S0):
            fails.append(f"depends on the column means (trial {trial})")
        if not _close(ref["lw_covariance"](X[::-1]), S0):
            fails.append(f"depends on the order of the rows (trial {trial})")
        c = rng.uniform(0.1, 10)
        if not (_close(ref["lw_shrinkage"]([[c * v for v in r] for r in X]), d0)
                and _close(ref["lw_covariance"]([[c * v for v in r] for r in X]), [[c * c * v for v in r] for r in S0])):
            fails.append(f"not scale equivariant (trial {trial})")
        mean = [sum(r[j] for r in X) / T for j in range(N)]
        trS = sum(sum((r[j] - mean[j]) ** 2 for r in X) / T for j in range(N))
        if not math.isclose(sum(S0[i][i] for i in range(N)), trS, rel_tol=1e-9):
            fails.append(f"trace not preserved (trial {trial})")
    return fails
