"""Leave-one-out cross-validation from a single fit.

Let A = [1 | X], beta = (A'A)^-1 A'y, residuals e = y - A beta, and leverages h_i = a_i' (A'A)^-1 a_i (the
diagonal of the hat matrix H = A (A'A)^-1 A', so that yhat = H y).

Claim: the prediction error for row i from the fit WITHOUT row i is e_i / (1 - h_i).

Proof without matrix identities. Let m_i be the leave-one-out prediction. Replace y_i by m_i in the full data.
The leave-one-out fit has zero error on that modified row and is already optimal on the others, so it is also
the full-data fit to the modified y. Fitted values are linear in y:

    m_i = (H y)_i - h_i y_i + h_i m_i     =>     y_i - m_i = (y_i - yhat_i) / (1 - h_i).

(The same thing via Sherman-Morrison: (A'A - a a')^-1 = G + G a a' G / (1 - a'G a) with G = (A'A)^-1.)

Ridge with a fixed penalty is OLS on the data augmented with sqrt(lam) * I rows and zero responses; deleting a
real row leaves the augmented rows alone, so the same identity holds with H = X (X'X + lam I)^-1 X'.

If h_i = 1 the fit is forced through point i and the fit without it is not unique: return None.

Time O(n p^2 + p^3), space O(n p) for the copied design (O(p^2) beyond the input).
"""

ONE = 1e-9


def _inverse(M):
    """Inverse of a symmetric positive definite matrix by Gauss-Jordan with partial pivoting."""
    p = len(M)
    aug = [list(map(float, row)) + [1.0 if i == j else 0.0 for j in range(p)] for i, row in enumerate(M)]
    for c in range(p):
        piv = max(range(c, p), key=lambda r: abs(aug[r][c]))
        aug[c], aug[piv] = aug[piv], aug[c]
        d = aug[c][c]
        aug[c] = [v / d for v in aug[c]]
        for r in range(p):
            if r != c and aug[r][c] != 0.0:
                f = aug[r][c]
                aug[r] = [a - f * b for a, b in zip(aug[r], aug[c])]
    return [row[p:] for row in aug]


def _loo(A, y, lam):
    """Mean squared deleted residual for the linear smoother A (A'A + lam I)^-1 A'."""
    n, p = len(A), len(A[0])
    gram = [[0.0] * p for _ in range(p)]
    moment = [0.0] * p
    for row, yi in zip(A, y):
        for a in range(p):
            ra = row[a]
            moment[a] += ra * yi
            g = gram[a]
            for b in range(a, p):
                g[b] += ra * row[b]
    for a in range(p):
        gram[a][a] += lam
        for b in range(a):
            gram[a][b] = gram[b][a]
    inv = _inverse(gram)
    beta = [sum(inv[a][b] * moment[b] for b in range(p)) for a in range(p)]
    total = 0.0
    for row, yi in zip(A, y):
        ga = [sum(g[b] * row[b] for b in range(p)) for g in inv]      # (A'A + lam I)^-1 a_i
        h = sum(row[a] * ga[a] for a in range(p))
        if h > 1.0 - ONE:
            return None
        e = yi - sum(row[a] * beta[a] for a in range(p))
        total += (e / (1.0 - h)) ** 2
    return total / n


def loocv_mse(X: list, y: list) -> float:
    return _loo([[1.0] + [float(v) for v in row] for row in X], y, 0.0)


def loocv_ridge(X: list, y: list, lam: float) -> float:
    return _loo([[float(v) for v in row] for row in X], y, float(lam))
