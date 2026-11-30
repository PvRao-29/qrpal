"""Independent oracle for rolling-zscore: exact prefix sums.

Prefix sums of x and x^2 in exact fractions give every window's sum S1 and sum of squares S2 by subtraction, and the
sample variance (S2 - S1^2 / w) / (w - 1), exactly (the textbook formula that cancels in floating point is harmless
here). A window whose exact variance is 0 gives None; otherwise z = (x_t - mean) / sqrt(var) at 40 digits.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def rolling_zscore(xs, window):
    n, w = len(xs), window
    out = [None] * n
    if w < 2 or w > n:
        return out
    X = [F(x) for x in xs]
    p1, p2 = [F(0)], [F(0)]
    for x in X:
        p1.append(p1[-1] + x)
        p2.append(p2[-1] + x * x)
    with localcontext() as c:
        c.prec = 40
        for t in range(w - 1, n):
            s1, s2 = p1[t + 1] - p1[t + 1 - w], p2[t + 1] - p2[t + 1 - w]
            var = (s2 - s1 * s1 / w) / (w - 1)
            if var == 0:
                continue
            z = (X[t] - s1 / w)
            zd = D(z.numerator) / D(z.denominator)
            vd = D(var.numerator) / D(var.denominator)
            out[t] = float(zd / vd.sqrt())
    return out
