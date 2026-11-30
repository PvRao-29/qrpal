"""Independent oracle for nearest-neighbours.

- knn: every row's squared distance computed exactly (fractions); the k nearest chosen by repeatedly taking the
  minimum of (distance, index) among the rows not yet taken (a selection, not a sort);
- kernel: the raw weights exp(-d^2 / (2 h^2)) in 50-digit decimals, whose exponent range does not underflow even at
  e^-5000, so no rescaling is needed: the weighted mean is formed directly.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _d2(row, x0):
    return sum((F(a) - F(b)) ** 2 for a, b in zip(row, x0))


def knn_predict(X, y, x0, k):
    d2 = [(_d2(row, x0), i) for i, row in enumerate(X)]
    chosen = []
    for _ in range(k):
        best = min(p for p in d2 if p[1] not in chosen)
        chosen.append(best[1])
    return float(sum(F(y[i]) for i in chosen) / k)


def kernel_predict(X, y, x0, bandwidth):
    with localcontext() as c:
        c.prec = 50
        c.Emin = -10 ** 8
        h = D(repr(float(bandwidth)))
        w = []
        for row in X:
            d = _d2(row, x0)
            w.append((-(D(d.numerator) / D(d.denominator)) / (2 * h * h)).exp())
        return float(sum(wi * D(repr(float(yi))) for wi, yi in zip(w, y)) / sum(w))
