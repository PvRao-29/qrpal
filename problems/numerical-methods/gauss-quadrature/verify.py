"""Independent oracle for gauss-quadrature: no recurrences, no eigenvalues, no Newton, no Christoffel formula.

- The orthogonal polynomials from their explicit coefficient formulas, in exact integers/fractions:
      P_n(x) = 2^-n sum_k (-1)^k C(n, k) C(2n - 2k, n) x^(n - 2k),
      He_n(x) = n! sum_m (-1)^m x^(n - 2m) / (m! (n - 2m)! 2^m).
- Nodes: sign changes of the polynomial on a grid (refined until there are n of them), then bisection to 1e-60 in
  150-digit decimals.
- Weights: the n x n moment equations sum_i w_i x_i^k = (moment k of the weight function), k = 0..n-1, solved by
  Gaussian elimination in 150-digit decimals. Moments: 2/(k + 1) for even k on [-1, 1]; (k - 1)!! for the normal.
- normal_expectation: the oracle's own Hermite rule, with f evaluated in decimals.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as Fr
from math import comb, factorial

PREC = 150


def _legendre_coeffs(n):
    c = [Fr(0)] * (n + 1)                        # c[j] multiplies x^j
    for k in range(n // 2 + 1):
        c[n - 2 * k] = Fr((-1) ** k * comb(n, k) * comb(2 * n - 2 * k, n), 2 ** n)
    return c


def _hermite_coeffs(n):
    c = [Fr(0)] * (n + 1)
    for m in range(n // 2 + 1):
        c[n - 2 * m] = Fr((-1) ** m * factorial(n), factorial(m) * factorial(n - 2 * m) * 2 ** m)
    return c


def _eval(c, x):
    v = D(0)
    for a in reversed(c):
        v = v * x + a
    return v


def _roots(cf, lo, hi, n):
    c = [D(a.numerator) / D(a.denominator) for a in cf]
    m = 8 * n
    while True:
        grid = [lo + (hi - lo) * D(i) / m for i in range(m + 1)]
        vals = [_eval(c, g) for g in grid]
        brackets = [(grid[i], grid[i + 1]) for i in range(m) if vals[i] == 0 or (vals[i] > 0) != (vals[i + 1] > 0)]
        if len(brackets) == n:
            break
        m *= 2
    out = []
    for a, b in brackets:
        sa = _eval(c, a) > 0
        if _eval(c, a) == 0:
            out.append(a)
            continue
        while b - a > D("1e-60"):
            mid = (a + b) / 2
            v = _eval(c, mid)
            if v == 0:
                a = b = mid
                break
            if (v > 0) == sa:
                a = mid
            else:
                b = mid
        out.append((a + b) / 2)
    return out


def _weights(xs, moments):
    n = len(xs)
    A = [[x ** k if k else D(1) for x in xs] + [moments[k]] for k in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(A[r][col]))
        A[col], A[piv] = A[piv], A[col]
        for r in range(col + 1, n):
            f = A[r][col] / A[col][col]
            A[r] = [u - f * v for u, v in zip(A[r], A[col])]
    w = [D(0)] * n
    for r in range(n - 1, -1, -1):
        w[r] = (A[r][n] - sum(A[r][c] * w[c] for c in range(r + 1, n))) / A[r][r]
    return w


def _dfact2(k):
    v = 1
    while k > 1:
        v *= k
        k -= 2
    return v


def _hermite_rule(n):
    xs = _roots(_hermite_coeffs(n), D(-(2 * n ** 0.5 + 2)), D(2 * n ** 0.5 + 2.1), n)
    moms = [D(_dfact2(k - 1)) if k % 2 == 0 else D(0) for k in range(n)]
    return xs, _weights(xs, moms)


def _clean(x):
    return 0.0 if abs(x) < D("1e-50") else float(x)


def gauss_legendre(n):
    with localcontext() as ctx:
        ctx.prec = PREC
        xs = _roots(_legendre_coeffs(n), D(-1), D("1.0001"), n)
        moms = [D(2) / (k + 1) if k % 2 == 0 else D(0) for k in range(n)]
        ws = _weights(xs, moms)
        return [[_clean(x) for x in xs], [float(w) for w in ws]]


def gauss_hermite(n):
    with localcontext() as ctx:
        ctx.prec = PREC
        xs, ws = _hermite_rule(n)
        return [[_clean(x) for x in xs], [float(w) for w in ws]]


def normal_expectation(kind, a, mu, sigma, n):
    with localcontext() as ctx:
        ctx.prec = PREC
        xs, ws = _hermite_rule(n)
        A, MU, S = D(a), D(mu), D(sigma)
        total = D(0)
        for x, w in zip(xs, ws):
            y = MU + S * x
            if kind == "exp":
                v = (A * y).exp()
            elif kind == "call":
                v = max(y.exp() - A, D(0))
            else:
                v = 1 / (1 + (-A * y).exp())
            total += w * v
        return float(total)


def check(ref):
    """An n-point rule integrates x^k exactly for every k <= 2n - 1."""
    fails = []
    for n in (1, 2, 5, 12, 20):
        xs, ws = ref["gauss_legendre"](n)
        for k in range(2 * n):
            got, want = sum(w * x ** k for x, w in zip(xs, ws)), (2 / (k + 1) if k % 2 == 0 else 0.0)
            if abs(got - want) > 1e-12 * max(1, want):
                fails.append(f"Gauss-Legendre n={n} misses x^{k}: {got} vs {want}")
                break
        xs, ws = ref["gauss_hermite"](n)
        for k in range(2 * n):
            want = float(_dfact2(k - 1)) if k % 2 == 0 else 0.0
            got = sum(w * x ** k for x, w in zip(xs, ws))
            if abs(got - want) > 1e-10 * max(1, want):
                fails.append(f"Gauss-Hermite n={n} misses E Z^{k}: {got} vs {want}")
                break
    return fails
