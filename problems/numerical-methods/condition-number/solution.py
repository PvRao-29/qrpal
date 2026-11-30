"""Condition numbers: singular values without squaring the matrix, error amplification, and the Hilbert matrix.

cond2: kappa_2(A) = sigma_max / sigma_min. Forming A^T A and taking its eigenvalues squares the condition number
(kappa(A^T A) = kappa(A)^2), and sigma_min^2 is then lost below u sigma_max^2: by kappa ~ 1e8 the answer is noise.
One-sided Jacobi (Hestenes) works on A itself: rotate pairs of columns until all columns are orthogonal; the
column norms are then the singular values. Each rotation zeroes the inner product of two columns:
    alpha = |a_p|^2, beta = |a_q|^2, gamma = a_p . a_q, zeta = (beta - alpha) / (2 gamma),
    t = sign(zeta) / (|zeta| + sqrt(1 + zeta^2)), c = 1 / sqrt(1 + t^2), s = c t,
    a_p <- c a_p - s a_q,  a_q <- s a_p + c a_q.
Sweeps over all pairs converge quadratically. Cost O(m n^2) per sweep.

amplification: the relative change of x = A^-1 b per relative change of b. Compute dx = A^-1 db by its own solve
(Gaussian elimination with partial pivoting), never as solve(b + db) - solve(b), which cancels. By
||dx|| <= ||A^-1|| ||db|| and ||b|| <= ||A|| ||x||, the ratio is at most kappa_2(A).

hilbert_cond: H_ij = 1 / (i + j + 1) is symmetric positive definite, so kappa_2 = lambda_max(H) / lambda_min(H)
= lambda_max(H) * lambda_max(H^-1). H^-1 has integer entries and is computed exactly with fractions; the largest
eigenvalue of each matrix comes from power iteration with a Rayleigh quotient, which is accurate for the largest
eigenvalue even when the matrix is badly conditioned. The smallest eigenvalue is never computed directly.
"""
import math
from fractions import Fraction


def _singular_values(A):
    m, n = len(A), len(A[0])
    cols = [[float(A[i][j]) for i in range(m)] for j in range(n)]
    for _ in range(60):
        rotated = False
        for p in range(n - 1):
            for q in range(p + 1, n):
                ap, aq = cols[p], cols[q]
                alpha = sum(x * x for x in ap)
                beta = sum(x * x for x in aq)
                gamma = sum(x * y for x, y in zip(ap, aq))
                if gamma == 0 or abs(gamma) <= 1e-17 * math.sqrt(alpha * beta):
                    continue
                rotated = True
                zeta = (beta - alpha) / (2 * gamma)
                t = math.copysign(1.0, zeta) / (abs(zeta) + math.sqrt(1 + zeta * zeta))
                c = 1 / math.sqrt(1 + t * t)
                s = c * t
                cols[p] = [c * x - s * y for x, y in zip(ap, aq)]
                cols[q] = [s * x + c * y for x, y in zip(ap, aq)]
        if not rotated:
            break
    return sorted(math.sqrt(sum(x * x for x in col)) for col in cols)


def cond2(A: list) -> float:
    s = _singular_values(A)
    return s[-1] / s[0]


def _solve(A, b):
    n = len(A)
    M = [[float(v) for v in row] + [float(bi)] for row, bi in zip(A, b)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        for r in range(col + 1, n):
            f = M[r][col] / M[col][col]
            if f:
                for c in range(col, n + 1):
                    M[r][c] -= f * M[col][c]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        x[r] = (M[r][n] - sum(M[r][c] * x[c] for c in range(r + 1, n))) / M[r][r]
    return x


def _norm(v):
    m = max(abs(x) for x in v)
    return 0.0 if m == 0 else m * math.sqrt(sum((x / m) ** 2 for x in v))


def amplification(A: list, b: list, db: list) -> float:
    x, dx = _solve(A, b), _solve(A, db)
    return (_norm(dx) / _norm(x)) / (_norm(db) / _norm(b))


def _lambda_max(M):
    n = len(M)
    v = [1.0] * n
    lam = 0.0
    for _ in range(500):
        w = [sum(M[i][j] * v[j] for j in range(n)) for i in range(n)]
        nw = _norm(w)
        new = sum(a * b for a, b in zip(v, w)) / sum(a * a for a in v)
        v = [x / nw for x in w]
        if abs(new - lam) <= 1e-15 * abs(new):
            return new
        lam = new
    return lam


def hilbert_cond(n: int) -> float:
    H = [[Fraction(1, i + j + 1) for j in range(n)] for i in range(n)]
    inv = [[Fraction(int(i == j)) for j in range(n)] for i in range(n)]
    M = [row[:] for row in H]
    for col in range(n):                         # exact Gauss-Jordan (H is positive definite: no pivoting needed)
        p = M[col][col]
        M[col] = [x / p for x in M[col]]
        inv[col] = [x / p for x in inv[col]]
        for r in range(n):
            if r != col and M[r][col] != 0:
                f = M[r][col]
                M[r] = [a - f * b for a, b in zip(M[r], M[col])]
                inv[r] = [a - f * b for a, b in zip(inv[r], inv[col])]
    Hf = [[float(x) for x in row] for row in H]
    If = [[float(x) for x in row] for row in inv]
    return _lambda_max(Hf) * _lambda_max(If)
