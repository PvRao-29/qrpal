"""Independent oracle for Standard Errors You Can Believe.

No S matrix and no sandwich product. Write beta_hat - beta = sum_t psi_t with influence vectors
psi_t = (A'A)^-1 a_t e_t (exact fractions; (A'A)^-1 from exact solves). The estimated variance of coefficient j
is then a quadratic form over all pairs of periods,
    Var_j = sum_s sum_t K(|s - t|) psi_sj psi_tj,   K(l) = max(0, 1 - l / (L + 1))  (Bartlett),
with L = 0 for HC0 (only s = t survives). Square roots at 40 digits.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _psi(X, y):
    n = len(y)
    A = [[F(1)] + [F(v) for v in row] for row in X]
    p = len(A[0])
    gram = [[sum(r[a] * r[b] for r in A) for b in range(p)] for a in range(p)]
    aug = [gram[i][:] + [F(int(i == j)) for j in range(p)] for i in range(p)]
    for c in range(p):
        piv = next(r for r in range(c, p) if aug[r][c] != 0)
        aug[c], aug[piv] = aug[piv], aug[c]
        d = aug[c][c]
        aug[c] = [v / d for v in aug[c]]
        for r in range(p):
            if r != c and aug[r][c] != 0:
                f = aug[r][c]
                aug[r] = [a - f * b for a, b in zip(aug[r], aug[c])]
    inv = [row[p:] for row in aug]
    beta = [sum(inv[a][b] * sum(r[b] * F(v) for r, v in zip(A, y)) for b in range(p)) for a in range(p)]
    e = [F(v) - sum(b * x for b, x in zip(beta, r)) for r, v in zip(A, y)]
    return [[sum(inv[j][b] * A[t][b] for b in range(p)) * e[t] for j in range(p)] for t in range(n)], p


def _se(X, y, L):
    psi, p = _psi(X, y)
    n = len(psi)
    out = []
    for j in range(p):
        z = [psi[t][j] for t in range(n)]
        v = sum(z[t] * z[t] for t in range(n))
        for l in range(1, L + 1):
            w = 1 - F(l, L + 1)
            v += 2 * w * sum(z[t] * z[t - l] for t in range(l, n))
        with localcontext() as c:
            c.prec = 40
            out.append(float((D(v.numerator) / D(v.denominator)).sqrt()) if v > 0 else 0.0)
    return out


def robust_se(X, y):
    return _se(X, y, 0)


def newey_west_se(X, y, lags):
    return _se(X, y, lags)
