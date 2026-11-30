"""Tridiagonal systems: Thomas, partial pivoting, and the cyclic case by Sherman-Morrison.

Thomas (Gaussian elimination without pivoting, specialised): forward sweep
    w = sub[i-1] / d'[i-1],   d'[i] = diag[i] - w sup[i-1],   r'[i] = rhs[i] - w r'[i-1],
then back substitution x[i] = (r'[i] - sup[i] x[i+1]) / d'[i]. O(n). Without pivoting it is safe when the matrix is
diagonally dominant by rows (|diag_i| >= |sub| + |sup|, strictly somewhere) or symmetric positive definite: then
every d'[i] stays at least as large as the dominance margin, the multipliers are bounded by 1, and nothing grows.
A pivot that is exactly 0 returns None.

Pivoted: at step i only rows i and i+1 have entries in column i, so partial pivoting chooses between those two.
A swap moves row i+1's superdiagonal into position (i, i+2): one extra band of fill-in. Still O(n).

Cyclic: A = T + u v^T with gamma = -diag[0], u = (gamma, 0, ..., 0, sup[n-1]), v = (1, 0, ..., 0, sub[0] / gamma)
and T the plain tridiagonal matrix with T00 = diag[0] - gamma and T_{n-1,n-1} = diag[n-1] - sup[n-1] sub[0] / gamma.
Solve T y = rhs and T z = u with Thomas; Sherman-Morrison gives x = y - (v.y) / (1 + v.z) z. Two O(n) solves.
(gamma = -diag[0] keeps T00 = 2 diag[0], away from zero.)

Time O(n), space O(n).
"""


def thomas(sub: list, diag: list, sup: list, rhs: list) -> list:
    n = len(diag)
    d, r = [float(diag[0])], [float(rhs[0])]
    if d[0] == 0:
        return None
    for i in range(1, n):
        w = sub[i - 1] / d[i - 1]
        d.append(diag[i] - w * sup[i - 1])
        r.append(rhs[i] - w * r[i - 1])
        if d[i] == 0:
            return None
    x = [0.0] * n
    x[-1] = r[-1] / d[-1]
    for i in range(n - 2, -1, -1):
        x[i] = (r[i] - sup[i] * x[i + 1]) / d[i]
    return x


def tridiag_pivoted(sub: list, diag: list, sup: list, rhs: list) -> list:
    n = len(diag)
    # U is upper triangular with three bands: u0 (diagonal), u1 (first super), u2 (second super, fill-in)
    u0, u1, u2, b = [0.0] * n, [0.0] * n, [0.0] * n, [0.0] * n
    cur = [float(diag[0]), float(sup[0]) if n > 1 else 0.0, 0.0, float(rhs[0])]      # row i: cols i, i+1, i+2
    for i in range(n - 1):
        nxt = [float(sub[i]), float(diag[i + 1]), float(sup[i + 1]) if i + 1 < n - 1 else 0.0, float(rhs[i + 1])]
        if abs(nxt[0]) > abs(cur[0]):
            cur, nxt = nxt, cur
        if cur[0] == 0:
            return None
        m = nxt[0] / cur[0]
        u0[i], u1[i], u2[i], b[i] = cur[0], cur[1], cur[2], cur[3]
        # what is left of the other row, now starting at column i+1: cols i+1, i+2, i+3
        cur = [nxt[1] - m * cur[1], nxt[2] - m * cur[2], 0.0, nxt[3] - m * cur[3]]
    if cur[0] == 0:
        return None
    u0[n - 1], b[n - 1] = cur[0], cur[3]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        s = b[i]
        if i + 1 < n:
            s -= u1[i] * x[i + 1]
        if i + 2 < n:
            s -= u2[i] * x[i + 2]
        x[i] = s / u0[i]
    return x


def cyclic_tridiag(sub: list, diag: list, sup: list, rhs: list) -> list:
    n = len(diag)
    gamma = -diag[0]
    alpha, beta = sup[n - 1], sub[0]                 # A[n-1][0] and A[0][n-1]
    d = list(map(float, diag))
    d[0] -= gamma
    d[n - 1] -= alpha * beta / gamma
    lo, hi = list(sub[1:]), list(sup[:n - 1])        # the plain tridiagonal part
    y = thomas(lo, d, hi, rhs)
    u = [0.0] * n
    u[0], u[n - 1] = gamma, alpha
    z = thomas(lo, d, hi, u)
    if y is None or z is None:
        return None
    vy = y[0] + beta / gamma * y[n - 1]
    vz = z[0] + beta / gamma * z[n - 1]
    f = vy / (1 + vz)
    return [a - f * c for a, c in zip(y, z)]
