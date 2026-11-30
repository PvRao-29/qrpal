"""Independent oracle for condition-number: high-precision eigenvalues instead of singular values.

- cond2: form A^T A exactly in 100-digit decimals (squaring the condition number is harmless with 100 digits) and
  find its eigenvalues with the classical two-sided Jacobi method; kappa_2 = sqrt(lambda_max / lambda_min).
- amplification: solve A x = b and A dx = db exactly in fractions (Gauss-Jordan), norms in 60-digit decimals.
- hilbert_cond: the Hilbert matrix from exact fractions, its eigenvalues by the same Jacobi method in 100 digits;
  lambda_min is computed directly (100 digits leave about 84 even for n = 12, where kappa ~ 1.7e16).
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as Fr

PREC = 100


def _jacobi_eigenvalues(S):
    n = len(S)
    A = [row[:] for row in S]
    tol = D(10) ** (-(PREC - 10))
    for _ in range(100):
        off = sum(A[i][j] * A[i][j] for i in range(n) for j in range(n) if i != j)
        scale = sum(A[i][i] * A[i][i] for i in range(n))
        if off <= tol * tol * scale:
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if A[p][q] == 0:
                    continue
                theta = (A[q][q] - A[p][p]) / (2 * A[p][q])
                sign = 1 if theta >= 0 else -1
                t = sign / (abs(theta) + (theta * theta + 1).sqrt())
                c = 1 / (t * t + 1).sqrt()
                s = t * c
                for k in range(n):
                    akp, akq = A[k][p], A[k][q]
                    A[k][p], A[k][q] = c * akp - s * akq, s * akp + c * akq
                for k in range(n):
                    apk, aqk = A[p][k], A[q][k]
                    A[p][k], A[q][k] = c * apk - s * aqk, s * apk + c * aqk
    return sorted(A[i][i] for i in range(n))


def cond2(A):
    with localcontext() as ctx:
        ctx.prec = PREC
        m, n = len(A), len(A[0])
        M = [[D(v) for v in row] for row in A]
        S = [[sum(M[k][i] * M[k][j] for k in range(m)) for j in range(n)] for i in range(n)]
        ev = _jacobi_eigenvalues(S)
        return float((ev[-1] / ev[0]).sqrt())


def _exact_solve(A, b):
    n = len(A)
    M = [[Fr(v) for v in row] + [Fr(bi)] for row, bi in zip(A, b)]
    for col in range(n):
        piv = next(r for r in range(col, n) if M[r][col] != 0)
        M[col], M[piv] = M[piv], M[col]
        p = M[col][col]
        M[col] = [v / p for v in M[col]]
        for r in range(n):
            if r != col and M[r][col] != 0:
                f = M[r][col]
                M[r] = [u - f * v for u, v in zip(M[r], M[col])]
    return [M[r][n] for r in range(n)]


def amplification(A, b, db):
    x, dx = _exact_solve(A, b), _exact_solve(A, db)
    with localcontext() as ctx:
        ctx.prec = 60
        nrm = lambda v: sum(D(t.numerator) / D(t.denominator) * (D(t.numerator) / D(t.denominator)) for t in v).sqrt()
        return float((nrm(dx) / nrm(x)) / (nrm([Fr(t) for t in db]) / nrm([Fr(t) for t in b])))


def hilbert_cond(n):
    with localcontext() as ctx:
        ctx.prec = PREC
        H = [[D(1) / (i + j + 1) for j in range(n)] for i in range(n)]
        ev = _jacobi_eigenvalues(H)
        return float(ev[-1] / ev[0])


def check(ref):
    """kappa is invariant under scaling A and under multiplying by an orthogonal matrix; amplification <= kappa."""
    import math
    import random
    rng = random.Random(13)
    fails = []
    for _ in range(20):
        n = rng.randint(2, 5)
        A = [[rng.uniform(-1, 1) for _ in range(n)] for _ in range(n)]
        k = ref["cond2"](A)
        k2 = ref["cond2"]([[3.7 * v for v in row] for row in A])
        th = rng.uniform(0, 3)
        Q = [[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]]
        QA = [r[:] for r in A]
        QA[0] = [Q[0][0] * a + Q[0][1] * b for a, b in zip(A[0], A[1])]
        QA[1] = [Q[1][0] * a + Q[1][1] * b for a, b in zip(A[0], A[1])]
        k3 = ref["cond2"](QA)
        if not (math.isclose(k, k2, rel_tol=1e-9) and math.isclose(k, k3, rel_tol=1e-8)):
            fails.append(f"cond2 not invariant under scaling or rotation: {k}, {k2}, {k3}")
            break
        b = [rng.uniform(-1, 1) for _ in range(n)]
        db = [rng.uniform(-1, 1) * 1e-6 for _ in range(n)]
        if ref["amplification"](A, b, db) > k * (1 + 1e-9):
            fails.append("amplification exceeds the condition number")
            break
    return fails
