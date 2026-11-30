"""Independent oracle for cross-validation, in exact fractions (inputs read as the decimals they are written as).

Rows are labelled with their fold by cumulative sizes; each training set's ridge is solved by Cramer's rule; fold
scores, means, the best lambda (exact ties go to the largest) and the one-standard-error rule are all exact, the last
compared without a square root: m(lam) - m(best) <= se  <=>  the difference is <= 0, or its square is <= se^2.
"""
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _det(M):
    M = [r[:] for r in M]
    n, sign, prev = len(M), 1, F(1)
    for k in range(n - 1):
        if M[k][k] == 0:
            sw = next((r for r in range(k + 1, n) if M[r][k] != 0), None)
            if sw is None:
                return F(0)
            M[k], M[sw] = M[sw], M[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                M[i][j] = (M[i][j] * M[k][k] - M[i][k] * M[k][j]) / prev
        prev = M[k][k]
    return sign * M[n - 1][n - 1]


def _labels(n, k):
    lab = []
    for f in range(k):
        lab += [f] * (n // k + (1 if f < n % k else 0))
    return lab


def kfold_indices(n, k):
    lab = _labels(n, k)
    return [[lab.index(f), len(lab) - lab[::-1].index(f)] for f in range(k)]


def _scores(X, y, lam, k):
    n, p = len(X), len(X[0])
    Xq, Y, L = [[_q(v) for v in r] for r in X], [_q(v) for v in y], _q(lam)
    lab, out = _labels(n, k), []
    for f in range(k):
        tr = [i for i in range(n) if lab[i] != f]
        te = [i for i in range(n) if lab[i] == f]
        G = [[sum(Xq[i][a] * Xq[i][b] for i in tr) + (L if a == b else 0) for b in range(p)] for a in range(p)]
        rhs = [sum(Xq[i][a] * Y[i] for i in tr) for a in range(p)]
        d = _det(G)
        b = [_det([row[:j] + [rhs[i]] + row[j + 1:] for i, row in enumerate(G)]) / d for j in range(p)]
        out.append(sum((Y[i] - sum(b[j] * Xq[i][j] for j in range(p))) ** 2 for i in te) / len(te))
    return out


def cv_mse_ridge(X, y, lam, k):
    return float(sum(_scores(X, y, lam, k)) / k)


def _best(X, y, lams, k):
    means = {lam: sum(_scores(X, y, lam, k)) / k for lam in lams}
    lo = min(means.values())
    return max(lam for lam in lams if means[lam] == lo), means


def best_lambda(X, y, lams, k):
    return _best(X, y, lams, k)[0]


def one_se_lambda(X, y, lams, k):
    best, means = _best(X, y, lams, k)
    e = _scores(X, y, best, k)
    m = means[best]
    se2 = sum((v - m) ** 2 for v in e) / (k - 1) / k
    return max(lam for lam in lams if means[lam] - m <= 0 or (means[lam] - m) ** 2 <= se2)
