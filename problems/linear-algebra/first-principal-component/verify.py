"""Independent oracle for first-principal-component: a full Jacobi eigen-decomposition (with the rotations
accumulated into eigenvectors) instead of power iteration. The top eigenpair is read off, the vector normalised and
its sign fixed so that its largest entry in absolute value is positive."""
import math


def _jacobi(A):
    n = len(A)
    S = [[float(v) for v in row] for row in A]
    V = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for _ in range(100):
        off = sum(S[i][j] ** 2 for i in range(n) for j in range(n) if i != j)
        if off < 1e-30:
            break
        for p in range(n):
            for q in range(p + 1, n):
                if abs(S[p][q]) < 1e-300:
                    continue
                th = 0.5 * math.atan2(2 * S[p][q], S[q][q] - S[p][p])
                c, s = math.cos(th), math.sin(th)
                for k in range(n):
                    sp, sq = S[k][p], S[k][q]
                    S[k][p], S[k][q] = c * sp - s * sq, s * sp + c * sq
                for k in range(n):
                    sp, sq = S[p][k], S[q][k]
                    S[p][k], S[q][k] = c * sp - s * sq, s * sp + c * sq
                for k in range(n):
                    vp, vq = V[k][p], V[k][q]
                    V[k][p], V[k][q] = c * vp - s * vq, s * vp + c * vq
    i = max(range(n), key=lambda j: S[j][j])
    return S[i][i], [V[k][i] for k in range(n)]


def top_eigenvalue(A):
    return _jacobi(A)[0]


def explained_variance(A):
    tr = sum(A[i][i] for i in range(len(A)))
    return None if tr <= 0 else _jacobi(A)[0] / tr


def top_eigenvector(A):
    _, v = _jacobi(A)
    norm = math.sqrt(sum(x * x for x in v))
    big = max(v, key=abs)
    return [x / norm * math.copysign(1.0, big) for x in v]
