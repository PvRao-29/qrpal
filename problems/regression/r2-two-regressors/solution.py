"""R^2 from three correlations.

Standardise y, x1, x2. The regression of y on (x1, x2) then depends only on the correlations:
with Rxx = [[1, r12], [r12, 1]] and c = (r1, r2),

    beta = Rxx^-1 c,      R^2 = c' Rxx^-1 c = (r1^2 + r2^2 - 2 r1 r2 r12) / (1 - r12^2).

The three numbers are correlations of real variables iff the 3x3 correlation matrix is positive semidefinite,
which (entries in [-1, 1]) is  det = 1 + 2 r1 r2 r12 - r1^2 - r2^2 - r12^2 >= 0.  In fact
det = (1 - r12^2) (1 - R^2): "valid" is the same statement as "R^2 <= 1".

Bounds over r12. det >= 0 gives r12 in [r1 r2 - w, r1 r2 + w] with w = sqrt((1 - r1^2)(1 - r2^2)); at either end
det = 0, so R^2 = 1. For the minimum,

    R^2 - r2^2 = (r1 - r2 r12)^2 / (1 - r12^2) >= 0     (and the same with 1 and 2 swapped),

so R^2 >= max(r1^2, r2^2), with equality at r12 = (weaker r) / (stronger r), which is feasible. When
|r1| = |r2| that point is r12 = +-1 and the bound is approached but not attained.

Time O(1), space O(1).
"""

PSD_TOL = 1e-9


def r2_both(r1: float, r2: float, r12: float) -> float:
    if abs(r12) >= 1.0:
        return None
    det = 1.0 + 2.0 * r1 * r2 * r12 - r1 * r1 - r2 * r2 - r12 * r12
    if det < -PSD_TOL:
        return None
    return min(1.0, (r1 * r1 + r2 * r2 - 2.0 * r1 * r2 * r12) / (1.0 - r12 * r12))


def r2_bounds(r1: float, r2: float) -> list:
    return [max(r1 * r1, r2 * r2), 1.0]
