"""Independent oracle for variance-reduction.

- Estimates: the antithetic average summed in 50-digit decimals; the control-variate estimate as the intercept of
  the least-squares regression of f(U) on (1, U - 1/2), solved from its 2x2 normal equations in exact fractions
  (exp values from 50-digit decimals, converted exactly).
- Exact factors, polynomials: every moment integrated exactly by a closed Newton-Cotes rule with enough points
  (weights found by solving the moment equations in fractions), never by integrating term by term.
- Exact factors, exponentials: the moments from their power series in 60-digit decimals:
      E e^{cU} = sum c^k / (k! (k+1)),  E U e^{aU} = sum a^k / (k! (k+2)).
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as Fr


def _pv(coeffs, u):
    v = 0
    for c in coeffs:
        v = v * u + Fr(c)
    return v


def _values(kind, param, us):
    if kind == "exp":
        with localcontext() as c:
            c.prec = 50
            return [Fr((D(param) * D(u)).exp()) for u in us], [Fr((D(param) * (1 - D(u))).exp()) for u in us]
    return [_pv(param, Fr(u)) for u in us], [_pv(param, 1 - Fr(u)) for u in us]


def antithetic_estimate(kind, param, us):
    a, b = _values(kind, param, us)
    return float(sum(x + y for x, y in zip(a, b)) / (2 * len(us)))


def control_variate_estimate(kind, param, us):
    ys, _ = _values(kind, param, us)
    xs = [Fr(u) - Fr(1, 2) for u in us]
    n = len(us)
    sx, sxx = sum(xs), sum(x * x for x in xs)
    sy, sxy = sum(ys), sum(x * y for x, y in zip(xs, ys))
    det = n * sxx - sx * sx                               # normal equations [[n, sx], [sx, sxx]] [c, b] = [sy, sxy]
    return float((sy * sxx - sx * sxy) / det)


def _newton_cotes(deg):
    m = max(deg, 1)
    nodes = [Fr(i, m) for i in range(m + 1)]
    A = [[x ** k for x in nodes] + [Fr(1, k + 1)] for k in range(m + 1)]
    for col in range(m + 1):
        piv = next(r for r in range(col, m + 1) if A[r][col] != 0)
        A[col], A[piv] = A[piv], A[col]
        A[col] = [v / A[col][col] for v in A[col]]
        for r in range(m + 1):
            if r != col and A[r][col] != 0:
                f = A[r][col]
                A[r] = [u - f * v for u, v in zip(A[r], A[col])]
    return nodes, [A[r][m + 1] for r in range(m + 1)]


def _integrate(g, deg):
    nodes, w = _newton_cotes(deg)
    return sum(wi * g(x) for x, wi in zip(nodes, w))


def _poly_moments(coeffs):
    d = len(coeffs) - 1
    f = lambda u: _pv(coeffs, u)
    m = _integrate(f, d)
    ef2 = _integrate(lambda u: f(u) ** 2, 2 * d)
    efr = _integrate(lambda u: f(u) * f(1 - u), 2 * d)
    efu = _integrate(lambda u: f(u) * u, d + 1)
    return ef2 - m * m, efr - m * m, efu - m / 2


def _series(c, shift):
    total, term, k = D(0), D(1), 0                        # term = c^k / k!
    while True:
        add = term / (k + shift)
        total += add
        if abs(add) < D("1e-70") and k > abs(c) * 3:
            return total
        k += 1
        term = term * c / k


def _exp_moments(a):
    with localcontext() as ctx:
        ctx.prec = 60
        A = D(a)
        m = _series(A, 1)
        ef2 = _series(2 * A, 1)
        efu = _series(A, 2)
        return ef2 - m * m, A.exp() - m * m, efu - m / 2


def antithetic_vrf(kind, param):
    var, ca, _ = _exp_moments(param) if kind == "exp" else _poly_moments(param)
    if var == 0 or var + ca == 0:
        return None
    with localcontext() as ctx:
        ctx.prec = 60
        return float(var / (var + ca)) if kind == "exp" else float(Fr(var) / (var + ca))


def control_vrf(kind, param):
    var, _, cu = _exp_moments(param) if kind == "exp" else _poly_moments(param)
    if var == 0:
        return None
    with localcontext() as ctx:
        ctx.prec = 60
        rho2 = cu * cu * 12 / var
        if rho2 == 1:
            return None
        return float(1 / (1 - rho2))
