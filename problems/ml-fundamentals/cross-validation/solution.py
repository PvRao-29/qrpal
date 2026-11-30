"""K-fold cross-validation of a ridge penalty.

Folds. With base, extra = divmod(n, k), fold f holds base + 1 rows if f < extra and base rows otherwise;
the folds are consecutive blocks.

Fold score. Train on the rows outside the fold by solving the penalised normal equations

    (Xtr' Xtr + lam I) b = Xtr' ytr          (positive definite for lam > 0, so always solvable)

and score the rows inside it: e_f = mean over the fold of (y_i - x_i . b)^2. No row is ever predicted by a
model that saw it. The cross-validated error is the plain average m(lam) = (1/k) sum_f e_f.

Choosing lam. best_lambda takes the candidate with the smallest m, the larger lam on an exact tie.
The k fold scores also give a rough standard error for m: se = sd(e_1..e_k) / sqrt(k) with the sample
standard deviation. The one-standard-error rule returns the largest candidate whose m is at most
m(best) + se(best): the most heavily shrunk model that the data cannot tell apart from the best one.

Time O(k (n p^2 + p^3)) per candidate, space O(n p).
"""
import math


def kfold_indices(n: int, k: int) -> list:
    base, extra = divmod(n, k)
    folds, start = [], 0
    for f in range(k):
        end = start + base + (1 if f < extra else 0)
        folds.append([start, end])
        start = end
    return folds


def _ridge(X, y, lam):
    """Solve (X'X + lam I) b = X'y by Gaussian elimination with partial pivoting."""
    p = len(X[0])
    M = [[sum(row[i] * row[j] for row in X) + (lam if i == j else 0.0) for j in range(p)]
         + [sum(row[i] * yi for row, yi in zip(X, y))] for i in range(p)]
    for c in range(p):
        piv = max(range(c, p), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        for r in range(c + 1, p):
            f = M[r][c] / M[c][c]
            if f:
                for q in range(c, p + 1):
                    M[r][q] -= f * M[c][q]
    b = [0.0] * p
    for r in range(p - 1, -1, -1):
        b[r] = (M[r][p] - sum(M[r][q] * b[q] for q in range(r + 1, p))) / M[r][r]
    return b


def _fold_scores(X, y, lam, k):
    scores = []
    for start, end in kfold_indices(len(X), k):
        b = _ridge(X[:start] + X[end:], y[:start] + y[end:], lam)
        sq = [(y[i] - sum(x * bj for x, bj in zip(X[i], b))) ** 2 for i in range(start, end)]
        scores.append(sum(sq) / len(sq))
    return scores


def cv_mse_ridge(X: list, y: list, lam: float, k: int) -> float:
    return sum(_fold_scores(X, y, lam, k)) / k


def best_lambda(X: list, y: list, lams: list, k: int) -> float:
    best, best_m = None, None
    for lam in lams:
        m = cv_mse_ridge(X, y, lam, k)
        if best is None or m < best_m or (m == best_m and lam > best):
            best, best_m = lam, m
    return best


def one_se_lambda(X: list, y: list, lams: list, k: int) -> float:
    scores = {lam: _fold_scores(X, y, lam, k) for lam in lams}
    means = {lam: sum(e) / k for lam, e in scores.items()}
    best = best_lambda(X, y, lams, k)
    m = means[best]
    se = math.sqrt(sum((e - m) ** 2 for e in scores[best]) / (k - 1)) / math.sqrt(k)
    return max(lam for lam in lams if means[lam] <= m + se)
