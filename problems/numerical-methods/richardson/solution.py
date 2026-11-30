"""Richardson extrapolation.

If A(h) = A + c1 h^p + c2 h^(p+q) + c3 h^(p+2q) + ..., then with h' = h / r,
    (r^p A(h') - A(h)) / (r^p - 1) = A + c2' h^(p+q) + ...
removes the leading error term. Repeating on the new sequence removes the next one, which now has exponent
p + q, and so on (Neville's tableau):
    R[i][0] = A_i,   R[i][j] = R[i][j-1] + (R[i][j-1] - R[i-1][j-1]) / (r^(p + (j-1) q) - 1).
R[n-1][n-1] uses all n estimates and is exact if A(h) is a polynomial with n terms in that expansion.

Derivative: the central difference D(h) = (f(x+h) - f(x-h)) / (2h) has only even powers in its error (p = q = 2),
so D(h), D(h/2), ..., extrapolated with r = 2 gain two orders per level while h stays large enough that rounding
stays near u / h.

Time O(n^2), space O(n) (one row of the tableau at a time).
"""
import math


def richardson(estimates: list, ratio: float, p: int, q: int) -> float:
    if not estimates:
        return None
    prev = [float(estimates[0])]
    for i in range(1, len(estimates)):
        row = [float(estimates[i])]
        for j in range(1, i + 1):
            factor = ratio ** (p + (j - 1) * q) - 1.0
            row.append(row[j - 1] + (row[j - 1] - prev[j - 1]) / factor)
        prev = row
    return prev[-1]


def extrapolated_derivative(name: str, x: float, h: float, levels: int) -> float:
    f = getattr(math, name)
    ds = []
    for k in range(levels):
        hk = h / 2 ** k
        ds.append((f(x + hk) - f(x - hk)) / (2 * hk))
    return richardson(ds, 2.0, 2, 2)
