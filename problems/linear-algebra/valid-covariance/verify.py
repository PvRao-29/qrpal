"""Independent oracle for valid-covariance, exact where it matters.

- cholesky: symmetry checked exactly; positive definiteness by Sylvester's criterion (every leading principal minor
  > 0, exact); then the factor from an exact LDL' decomposition scaled by sqrt(D) (50-digit decimals);
- is_positive_semidefinite: the full criterion, every principal minor (all subsets of rows and columns, not only the
  leading ones) >= 0, in exact arithmetic;
- third_corr_range: bisection on c for where det [[1, a, b], [a, 1, c], [b, c, 1]] crosses zero, starting from the
  inside point c = a b.
Entries are read as the decimals they are written as; the statement's tests stay clear of its 1e-9 boundaries.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from itertools import combinations


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _det(M):
    n = len(M)
    if n == 0:
        return F(1)
    if n == 1:
        return M[0][0]
    return sum((-1) ** j * M[0][j] * _det([r[:j] + r[j + 1:] for r in M[1:]]) for j in range(n) if M[0][j] != 0)


def cholesky(A):
    n = len(A)
    M = [[_q(v) for v in row] for row in A]
    if any(M[i][j] != M[j][i] for i in range(n) for j in range(i)):
        return None
    if any(_det([row[:k] for row in M[:k]]) <= 0 for k in range(1, n + 1)):
        return None
    L1 = [[F(int(i == j)) for j in range(n)] for i in range(n)]
    Dg = [F(0)] * n
    for j in range(n):
        Dg[j] = M[j][j] - sum(L1[j][k] ** 2 * Dg[k] for k in range(j))
        for i in range(j + 1, n):
            L1[i][j] = (M[i][j] - sum(L1[i][k] * L1[j][k] * Dg[k] for k in range(j))) / Dg[j]
    with localcontext() as c:
        c.prec = 50
        s = [(D(d.numerator) / D(d.denominator)).sqrt() for d in Dg]
        return [[float(D(L1[i][j].numerator) / D(L1[i][j].denominator) * s[j]) for j in range(n)] for i in range(n)]


def is_positive_semidefinite(A):
    n = len(A)
    M = [[_q(v) for v in row] for row in A]
    return all(_det([[M[i][j] for j in S] for i in S]) >= 0 for k in range(1, n + 1) for S in combinations(range(n), k))


def third_corr_range(a, b):
    with localcontext() as c:
        c.prec = 50
        A, B = D(repr(float(a))), D(repr(float(b)))
        det = lambda x: 1 - A * A - B * B - x * x + 2 * A * B * x
        mid = A * B

        def edge(lo, hi):                    # det(lo) >= 0 > det(hi), or the end of [-1, 1]
            if det(hi) >= 0:
                return hi
            for _ in range(200):
                m = (lo + hi) / 2
                if det(m) >= 0:
                    lo = m
                else:
                    hi = m
            return lo
        return [float(edge(mid, D(-1))), float(edge(mid, D(1)))]


TOLERANCE = {"rtol": 1e-9, "atol": 1e-9}
