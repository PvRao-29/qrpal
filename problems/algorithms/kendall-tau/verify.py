"""Independent oracle for kendall-tau: loop over every pair (the quadratic method the problem forbids), with exact
counts; tau-b's square root taken in 50-digit decimals. Covers up to 2500 observations."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _counts(x, y):
    X = [F(repr(v)) if isinstance(v, float) else F(v) for v in x]
    Y = [F(repr(v)) if isinstance(v, float) else F(v) for v in y]
    n, s, tx, ty = len(X), 0, 0, 0
    for i in range(n):
        for j in range(i + 1, n):
            p = (X[i] - X[j]) * (Y[i] - Y[j])
            s += (p > 0) - (p < 0)
            tx += X[i] == X[j]
            ty += Y[i] == Y[j]
    return n, s, tx, ty


def kendall_tau(x, y):
    n, s, _, _ = _counts(x, y)
    return None if n < 2 else s / (n * (n - 1) // 2)


def kendall_tau_b(x, y):
    n, s, tx, ty = _counts(x, y)
    if n < 2:
        return None
    n0 = n * (n - 1) // 2
    den = (n0 - tx) * (n0 - ty)
    if den == 0:
        return None
    with localcontext() as c:
        c.prec = 50
        return float(D(s) / D(den).sqrt())


def covers(t):
    return len(t["args"][0]) <= 2500
