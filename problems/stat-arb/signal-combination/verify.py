"""Independent oracle for combining signals, by determinants instead of a linear solve.

In exact Fractions. The squared combined IC is the population R^2 of r on the signals, which equals
1 - det(M) / det(S) for the full correlation matrix M = [[1, ic'], [ic, S]] (a Schur complement identity); the
weights S^-1 ic come from Cramer's rule, each component a ratio of determinants. Determinants by fraction-exact
Bareiss elimination. Singular S is det(S) = 0 exactly, inconsistent inputs are det(M) < 0. Only the final square
root is a 50-digit decimal. check() confirms on the reference that no random weight vector beats combined_ic and
that the returned weights give a unit-variance signal whose IC equals combined_ic.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction


def F(x):
    return Fraction(repr(float(x)))


def _det(m):
    a = [row[:] for row in m]
    n, sign, prev = len(a), 1, Fraction(1)
    for k in range(n - 1):
        if a[k][k] == 0:
            p = next((r for r in range(k + 1, n) if a[r][k] != 0), None)
            if p is None:
                return Fraction(0)
            a[k], a[p] = a[p], a[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                a[i][j] = (a[i][j] * a[k][k] - a[i][k] * a[k][j]) / prev
        prev = a[k][k]
    return sign * a[n - 1][n - 1]


def _sqrt(q):
    with localcontext() as c:
        c.prec = 50
        return float((D(q.numerator) / D(q.denominator)).sqrt())


def _parts(ics, corr):
    S = [[F(v) for v in row] for row in corr]
    ic = [F(v) for v in ics]
    dS = _det(S)
    if dS == 0:
        return None
    M = [[Fraction(1)] + ic] + [[ic[i]] + S[i] for i in range(len(ic))]
    return S, ic, dS, 1 - _det(M) / dS


def combined_ic(ics, corr):
    p = _parts(ics, corr)
    if p is None or p[3] > 1:            # det(M) < 0: no joint correlation matrix exists
        return None
    return _sqrt(p[3])


def combo_weights(ics, corr):
    p = _parts(ics, corr)
    if p is None or p[3] > 1 or p[3] <= 0:
        return None
    S, ic, dS, r2 = p
    x = []
    for i in range(len(ic)):
        Si = [row[:i] + [ic[r]] + row[i + 1:] for r, row in enumerate(S)]
        x.append(_det(Si) / dS)
    s = _sqrt(r2)
    return [float(v) / s for v in x]


def equal_weight_ic(ics, corr):
    var = sum(F(v) for row in corr for v in row)
    if var == 0:
        return None
    return float(sum(F(v) for v in ics)) / _sqrt(var)


def check(ref):
    import math
    import random
    rng = random.Random(9)
    fails = []
    for trial in range(20):
        k = rng.randint(2, 6)
        L = [[rng.gauss(0, 0.7) for _ in range(2)] for _ in range(k)]
        raw = [[sum(a * b for a, b in zip(L[i], L[j])) + (i == j) for j in range(k)] for i in range(k)]
        S = [[raw[i][j] / math.sqrt(raw[i][i] * raw[j][j]) for j in range(k)] for i in range(k)]
        ic = [rng.uniform(-0.05, 0.05) for _ in range(k)]
        best = ref["combined_ic"](ic, S)
        w = ref["combo_weights"](ic, S)
        var = sum(w[i] * w[j] * S[i][j] for i in range(k) for j in range(k))
        if abs(var - 1) > 1e-9 or abs(sum(a * b for a, b in zip(w, ic)) - best) > 1e-9 * best:
            fails.append(f"combo_weights do not give a unit-variance signal with IC = combined_ic (trial {trial})")
        for _ in range(200):
            v = [rng.gauss(0, 1) for _ in range(k)]
            q = sum(v[i] * v[j] * S[i][j] for i in range(k) for j in range(k))
            if sum(a * b for a, b in zip(v, ic)) / math.sqrt(q) > best * (1 + 1e-9):
                fails.append(f"a random combination beats combined_ic (trial {trial})")
                break
    return fails
