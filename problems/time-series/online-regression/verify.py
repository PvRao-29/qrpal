"""Independent oracle for online-regression: keep every pair and recompute from scratch with explicit weights.

After n pairs, pair k (1-based) carries weight (1 - w)^(n-1) if k = 1 and w (1 - w)^(n-k) otherwise (unrolling the
recursions). beta minimises sum omega (y - beta x)^2, the correlation is the weighted cross moment over the root of
the product of the weighted squares, and the residual variance is sum omega (y - beta x)^2 itself (not
var_y - cov^2 / var_x). Exact fractions; square roots at 40 digits. Covers streams of up to 500 operations.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


class OnlineRegression:
    def __init__(self, weight):
        self.w, self.pairs = F(weight), []

    def update(self, x, y):
        self.pairs.append((F(x), F(y)))

    def _moments(self):
        n, w = len(self.pairs), self.w
        om = [(1 - w) ** (n - 1)] + [w * (1 - w) ** (n - k) for k in range(2, n + 1)]
        sxx = sum(o * x * x for o, (x, y) in zip(om, self.pairs))
        sxy = sum(o * x * y for o, (x, y) in zip(om, self.pairs))
        syy = sum(o * y * y for o, (x, y) in zip(om, self.pairs))
        return om, sxx, sxy, syy

    def beta(self):
        if not self.pairs:
            return None
        _, sxx, sxy, _ = self._moments()
        return None if sxx == 0 else float(sxy / sxx)

    def corr(self):
        if not self.pairs:
            return None
        _, sxx, sxy, syy = self._moments()
        if sxx == 0 or syy == 0:
            return None
        r2 = sxy * sxy / (sxx * syy)
        with localcontext() as c:
            c.prec = 40
            mag = float(D(r2.numerator).sqrt() / D(r2.denominator).sqrt())
        return mag if sxy >= 0 else -mag

    def residual_var(self):
        if self.corr() is None:
            return None
        om, sxx, sxy, _ = self._moments()
        b = sxy / sxx
        return float(sum(o * (y - b * x) ** 2 for o, (x, y) in zip(om, self.pairs)))


def covers(t):
    return len(t.get("ops", [])) <= 500
