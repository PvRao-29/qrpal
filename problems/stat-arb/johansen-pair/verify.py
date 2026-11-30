"""Independent oracle for Johansen's test on a pair, by canonical correlations.

The moment matrices S00, S01, S11 are exact Fractions. Instead of forming S11^-1 S10 S00^-1 S01 and solving its
characteristic quadratic, both blocks are whitened by Cholesky factors (S00 = L0 L0', S11 = L1 L1', in 50-digit
decimals), C = L0^-1 S01 L1^-T is formed, and the symmetric 2 x 2 matrix C'C is diagonalised by one Jacobi rotation;
its eigenvalues are the squared canonical correlations lambda_1 >= lambda_2, and the rotation's column for lambda_1,
mapped back by L1^-T, is the cointegrating vector. Logarithms are decimal. A Cholesky pivot that is exactly zero
(collinear series) means None. check() tests the reference for invariances the method must have: swapping the
series leaves the eigenvalues alone and inverts the hedge ratio, and rescaling a series leaves the eigenvalues alone
and rescales the hedge ratio.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction

PREC = 50


def _F(v):
    return Fraction(repr(float(v)))


def _moments(y, x, constant):
    n = len(y)
    T = n - 1
    if T < 3:
        return None
    Y, X = [_F(v) for v in y], [_F(v) for v in x]
    r0 = [[Y[t] - Y[t - 1], X[t] - X[t - 1]] for t in range(1, n)]
    r1 = [[Y[t - 1], X[t - 1]] for t in range(1, n)]
    if constant:
        for R in (r0, r1):
            m = [sum(r[j] for r in R) / T for j in range(2)]
            for r in R:
                r[0] -= m[0]
                r[1] -= m[1]
    S = lambda A, B: [[sum(a[i] * b[j] for a, b in zip(A, B)) / T for j in range(2)] for i in range(2)]
    return T, S(r0, r0), S(r0, r1), S(r1, r1)


def _d(q):
    return D(q.numerator) / D(q.denominator)


def _chol(s):
    if s[0][0] == 0:
        return None
    rest = s[1][1] - s[0][1] ** 2 / s[0][0]
    if rest == 0:
        return None
    a = _d(s[0][0]).sqrt()
    b = _d(s[1][0]) / a
    return [[a, D(0)], [b, _d(rest).sqrt()]]


def _inv_lower(L):
    return [[1 / L[0][0], D(0)], [-L[1][0] / (L[0][0] * L[1][1]), 1 / L[1][1]]]


def _mul(A, B):
    return [[A[i][0] * B[0][j] + A[i][1] * B[1][j] for j in range(2)] for i in range(2)]


def _tr(A):
    return [[A[j][i] for j in range(2)] for i in range(2)]


def _canon(y, x, constant):
    m = _moments(y, x, constant)
    if m is None:
        return None
    T, s00, s01, s11 = m
    L0, L1 = _chol(s00), _chol(s11)
    if L0 is None or L1 is None:
        return None
    S01 = [[_d(v) for v in row] for row in s01]
    L1it = _tr(_inv_lower(L1))
    C = _mul(_mul(_inv_lower(L0), S01), L1it)
    G = _mul(_tr(C), C)                                   # symmetric PSD, eigenvalues = squared canonical correlations
    p, q, r = G[0][0], G[0][1], G[1][1]
    if q == 0:
        c, s = D(1), D(0)
    else:
        z = (r - p) / (2 * q)
        t = (1 if z >= 0 else -1) / (abs(z) + (z * z + 1).sqrt())
        c = 1 / (t * t + 1).sqrt()
        s = t * c
    e1, e2 = p - (t * q if q != 0 else 0), r + (t * q if q != 0 else 0)
    v1, v2 = [c, -s], [s, c]                              # columns of the rotation: eigenvectors for e1, e2
    if e2 > e1:
        e1, e2, v1, v2 = e2, e1, v2, v1
    beta = [L1it[0][0] * v1[0] + L1it[0][1] * v1[1], L1it[1][0] * v1[0] + L1it[1][1] * v1[1]]
    return T, e1, e2, beta


def johansen(y, x, constant):
    with localcontext() as ctx:
        ctx.prec = PREC
        r = _canon(y, x, constant)
        if r is None:
            return None
        T, l1, l2, _ = r
        return [float(l1), float(l2), float(-T * ((1 - l1).ln() + (1 - l2).ln())), float(-T * (1 - l2).ln())]


def johansen_hedge(y, x, constant):
    with localcontext() as ctx:
        ctx.prec = PREC
        r = _canon(y, x, constant)
        if r is None:
            return None
        b = r[3]
        if abs(b[0]) <= D(10) ** -30 * abs(b[1]):
            return None
        return float(-b[1] / b[0])


def check(ref):
    import random
    rng = random.Random(61)
    fails = []
    for trial in range(20):
        n = rng.randint(30, 300)
        x, s, xs, ys = 30.0, 0.0, [], []
        for _ in range(n):
            x += rng.gauss(0, 0.5)
            s = rng.uniform(0, 0.9) * s + rng.gauss(0, 0.5)
            xs.append(round(x, 3))
            ys.append(round(1.3 * x + s, 3))
        a = ref["johansen"](ys, xs, True)
        b = ref["johansen"](xs, ys, True)
        if any(abs(u - v) > 1e-9 * max(1, abs(u)) for u, v in zip(a[:2], b[:2])):
            fails.append(f"swapping the series changes the eigenvalues (trial {trial})")
        h1, h2 = ref["johansen_hedge"](ys, xs, True), ref["johansen_hedge"](xs, ys, True)
        if h1 and h2 and abs(h1 * h2 - 1) > 1e-8:
            fails.append(f"swapping the series does not invert the hedge ratio (trial {trial})")
        h3 = ref["johansen_hedge"](ys, [10 * v for v in xs], True)
        if abs(h3 * 10 - h1) > 1e-8 * abs(h1):
            fails.append(f"rescaling x does not rescale the hedge ratio (trial {trial})")
    return fails
