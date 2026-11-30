"""Independent oracle for ar-fit-levinson: the definitions, solved directly (no Levinson-Durbin).

- autocovariances: the statement's biased estimator in exact fractions;
- yule_walker: the p x p Toeplitz system  sum_j phi_j g_{|i-j|} = g_i  solved by Gaussian elimination with partial
  pivoting in 60-digit decimals;
- pacf: phi_kk is the last coefficient of the order-k Yule-Walker solution, each order solved from scratch.
Covers orders up to 40 (the stretch test of order 1500 is what Levinson's O(p^2) recursion is for).
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _acov(xs, max_lag):
    n = len(xs)
    if max_lag >= n:
        return None
    X = [F(x) for x in xs]
    m = sum(X) / n
    d = [x - m for x in X]
    return [sum(d[t] * d[t - h] for t in range(h, n)) / n for h in range(max_lag + 1)]


def autocovariances(xs, max_lag):
    g = _acov(xs, max_lag)
    return None if g is None else [float(v) for v in g]


def _yw(g, p):
    A = [[g[abs(i - j)] for j in range(p)] + [g[i + 1]] for i in range(p)]
    for col in range(p):
        piv = max(range(col, p), key=lambda r: abs(A[r][col]))
        A[col], A[piv] = A[piv], A[col]
        d = A[col][col]
        A[col] = [v / d for v in A[col]]
        for r in range(p):
            if r != col and A[r][col] != 0:
                f = A[r][col]
                A[r] = [v - f * w for v, w in zip(A[r], A[col])]
    return [A[i][p] for i in range(p)]


def _gd(xs, lag):
    g = _acov(xs, lag)
    return None if g is None else [D(v.numerator) / D(v.denominator) for v in g]


def yule_walker(xs, p):
    with localcontext() as c:
        c.prec = 60
        g = _gd(xs, p)
        if g is None or max(xs) == min(xs):
            return None
        return [float(v) for v in _yw(g, p)]


def pacf(xs, max_lag):
    with localcontext() as c:
        c.prec = 60
        g = _gd(xs, max_lag)
        if g is None or max(xs) == min(xs):
            return None
        return [float(_yw(g, k)[-1]) for k in range(1, max_lag + 1)]


def covers(t):
    return t["args"][1] <= 40
