"""Independent oracle for factor neutralisation, in exact Fractions.

neutralise: the exposure columns are orthogonalised by exact Gram-Schmidt (a column that becomes exactly zero means
the exposures are collinear: None), and alpha is projected off them one at a time; no normal equations.
neutral_mv_portfolio: for books of up to 40 names, the full KKT system of the constrained problem,
    [D  B] [h  ]   [alpha]
    [B' 0] [lam] = [  0  ],
is solved by exact Gaussian elimination; for larger books, Gram-Schmidt in the inner product <u, v> = sum u v / d
(60-digit decimals: exact fractions with hundreds of different weights are too slow) gives the weighted residual
r, and h = r / d. check() confirms on the reference that the outputs are neutral
(B'h = 0), that neutralising twice changes nothing, and that the portfolio beats nearby neutral portfolios on its
objective.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction


def F(x):
    """The decimal value the input was written with (the tests use at most 5 decimals), as an exact fraction."""
    return Fraction(repr(float(x))) if not isinstance(x, Fraction) else x


def _gs_residual(alpha, cols, w):
    ip = lambda u, v: sum(x * y * z for x, y, z in zip(u, v, w))
    basis = []
    for c in cols:
        for q in basis:
            c = [x - ip(c, q) / ip(q, q) * y for x, y in zip(c, q)]
        if not any(c):
            return None
        basis.append(c)
    r = list(alpha)
    for q in basis:
        r = [x - ip(r, q) / ip(q, q) * y for x, y in zip(r, q)]
    return r


def neutralise(alpha, exposures):
    a = [F(x) for x in alpha]
    K = len(exposures[0]) if exposures else 0
    cols = [[F(row[j]) for row in exposures] for j in range(K)]
    r = _gs_residual(a, cols, [Fraction(1)] * len(a))
    return None if r is None else [float(x) for x in r]


def _kkt(a, cols, d):
    n, k = len(a), len(cols)
    size = n + k
    M = [[Fraction(0)] * (size + 1) for _ in range(size)]
    for i in range(n):
        M[i][i] = d[i]
        for j in range(k):
            M[i][n + j] = cols[j][i]
            M[n + j][i] = cols[j][i]
        M[i][size] = a[i]
    for c in range(size):
        p = next((r for r in range(c, size) if M[r][c] != 0), None)
        if p is None:
            return None
        M[c], M[p] = M[p], M[c]
        for r in range(size):
            if r != c and M[r][c] != 0:
                f = M[r][c] / M[c][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return [M[i][size] / M[i][i] for i in range(n)]


def neutral_mv_portfolio(alpha, exposures, idio_var):
    a, d = [F(x) for x in alpha], [F(x) for x in idio_var]
    K = len(exposures[0]) if exposures else 0
    cols = [[F(row[j]) for row in exposures] for j in range(K)]
    if len(a) <= 40:
        h = _kkt(a, cols, d)
        return None if h is None else [float(x) for x in h]
    with localcontext() as c:          # exact fractions with 200 different weights are too slow: 60 digits
        c.prec = 60
        dec = lambda q: D(q.numerator) / D(q.denominator)
        A, W = [dec(x) for x in a], [1 / dec(x) for x in d]
        ip = lambda u, v: sum(x * y * z for x, y, z in zip(u, v, W))
        basis = []
        for col in cols:
            v = [dec(x) for x in col]
            n0 = ip(v, v)
            for q in basis:
                v = [x - ip(v, q) / ip(q, q) * y for x, y in zip(v, q)]
            if ip(v, v) <= D(10) ** -40 * n0:
                return None
            basis.append(v)
        for q in basis:
            A = [x - ip(A, q) / ip(q, q) * y for x, y in zip(A, q)]
        return [float(x * w) for x, w in zip(A, W)]


def check(ref):
    import random
    rng = random.Random(14)
    fails = []
    for trial in range(15):
        n, k = rng.randint(5, 40), rng.randint(1, 4)
        a = [rng.gauss(0, 1) for _ in range(n)]
        B = [[rng.gauss(0, 1) for _ in range(k)] for _ in range(n)]
        d = [rng.uniform(0.1, 2) for _ in range(n)]
        h = ref["neutralise"](a, B)
        for name, v in (("neutralise", h), ("neutral_mv_portfolio", ref["neutral_mv_portfolio"](a, B, d))):
            exp = [sum(x * row[j] for x, row in zip(v, B)) for j in range(k)]
            if max(abs(e) for e in exp) > 1e-10 * max(1, max(abs(x) for x in v)):
                fails.append(f"{name} leaves exposure {exp} (trial {trial})")
        h2 = ref["neutralise"](h, B)
        if max(abs(x - y) for x, y in zip(h, h2)) > 1e-12:
            fails.append(f"neutralising twice changes the answer (trial {trial})")
        p = ref["neutral_mv_portfolio"](a, B, d)
        obj = lambda v: sum(x * y for x, y in zip(v, a)) - 0.5 * sum(x * x * z for x, z in zip(v, d))
        z = ref["neutralise"]([rng.gauss(0, 0.01) for _ in range(n)], B)       # a small neutral perturbation
        if obj([x + y for x, y in zip(p, z)]) > obj(p) + 1e-12:
            fails.append(f"a nearby neutral portfolio has a higher objective (trial {trial})")
    return fails
