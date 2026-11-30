"""Independent oracle for R-squared from Three Correlations: geometry instead of the normal equations.

- validity: the exact determinant of the correlation matrix (fractions of the float inputs), with the statement's
  -1e-9 allowance;
- r2_both: realise x1, x2, y as vectors in R^3 with exactly these inner products (Cholesky of the matrix, 40-digit
  decimals, a zero pivot on the boundary clamped to 0), then R^2 = |projection of y onto span(x1, x2)|^2,
  projecting with Gram-Schmidt;
- r2_bounds: scan r12 over its feasible interval (where the determinant is >= 0 and |r12| < 1) on a fine grid,
  refine the minimum with golden-section search, and approach the interval's ends from inside for the supremum.
"""
import math
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _det(r1, r2, r12):
    r1, r2, r12 = F(r1), F(r2), F(r12)
    return 1 - r1 * r1 - r2 * r2 - r12 * r12 + 2 * r1 * r2 * r12


def _proj_r2(r1, r2, r12):
    """R^2 of y on x1, x2 from vectors with the given correlations; order x1, x2, y for the Cholesky factor."""
    C = [[1, r12, r1], [r12, 1, r2], [r1, r2, 1]]
    L = [[D(0)] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(i + 1):
            s = D(repr(C[i][j])) - sum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                L[i][i] = s.sqrt() if s > 0 else D(0)
            else:
                L[i][j] = s / L[j][j] if L[j][j] != 0 else D(0)
    x1, x2, y = L
    dot = lambda a, b: sum(p * q for p, q in zip(a, b))
    e1 = [v / dot(x1, x1).sqrt() for v in x1]
    w = [b - dot(x2, e1) * a for a, b in zip(e1, x2)]
    e2 = [v / dot(w, w).sqrt() for v in w]
    return dot(y, e1) ** 2 + dot(y, e2) ** 2


def r2_both(r1, r2, r12):
    if abs(r12) == 1:
        return None
    if _det(r1, r2, r12) < F(-1, 10 ** 9):
        return None
    with localcontext() as c:
        c.prec = 40
        return float(min(D(1), _proj_r2(r1, r2, r12)))


def _r2f(r1, r2, r12):
    """Float version of the same projection, for the scan."""
    with localcontext() as c:
        c.prec = 30
        return float(_proj_r2(r1, r2, r12))


def r2_bounds(r1, r2):
    half = math.sqrt((1 - r1 * r1) * (1 - r2 * r2))
    lo, hi = max(-1.0, r1 * r2 - half), min(1.0, r1 * r2 + half)
    eps = 1e-12
    a, b = lo + eps, hi - eps
    N = 4000
    grid = [a + (b - a) * i / N for i in range(N + 1)]
    vals = [_r2f(r1, r2, x) for x in grid]
    i = min(range(len(vals)), key=vals.__getitem__)
    L, R = grid[max(0, i - 1)], grid[min(N, i + 1)]
    g = (math.sqrt(5) - 1) / 2
    for _ in range(120):
        m1, m2 = R - g * (R - L), L + g * (R - L)
        if _r2f(r1, r2, m1) < _r2f(r1, r2, m2):
            R = m2
        else:
            L = m1
    low = min(min(vals), _r2f(r1, r2, (L + R) / 2))
    high = max(vals)
    return [low, min(1.0, high)]


TOLERANCE = {"rtol": 1e-9, "atol": 1e-9}
