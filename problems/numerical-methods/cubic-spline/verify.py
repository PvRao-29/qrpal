"""Independent oracle for cubic-spline: no second-derivative system and no tridiagonal solve.

Each piece is written in power form, s_i(t) = a_i + b_i (t - x_i) + c_i (t - x_i)^2 + d_i (t - x_i)^3, and all
4(n-1) coefficients are found at once from the defining conditions (interpolation at both ends of every piece,
equal first and second derivatives at every interior knot, zero second derivative at the two ends), by sparse
Gaussian elimination in exact fractions. Values and the integral are then evaluated exactly from the power form.
"""
from bisect import bisect_right
from fractions import Fraction as Fr


def _solve_sparse(rows, nvar):
    """rows: list of (dict var -> coeff, rhs). Exact elimination, pivoting on the sparsest row."""
    rows = [(dict(r), b) for r, b in rows]
    pivots = {}
    for v in range(nvar):
        cand = [k for k, (r, _) in enumerate(rows) if r.get(v, 0) != 0]
        k = min(cand, key=lambda k: len(rows[k][0]))
        pr, pb = rows.pop(k)
        pv = pr[v]
        pr = {u: c / pv for u, c in pr.items()}
        pb = pb / pv
        for idx, (r, b) in enumerate(rows):
            f = r.get(v, 0)
            if f != 0:
                for u, c in pr.items():
                    r[u] = r.get(u, 0) - f * c
                    if r[u] == 0:
                        del r[u]
                rows[idx] = (r, b - f * pb)
        pivots[v] = (pr, pb)
    x = {}
    for v in range(nvar - 1, -1, -1):
        pr, pb = pivots[v]
        x[v] = pb - sum(c * x[u] for u, c in pr.items() if u != v)
    return [x[v] for v in range(nvar)]


def _pieces(xs, ys):
    X, Y = [Fr(x) for x in xs], [Fr(y) for y in ys]
    m = len(X) - 1
    A = lambda i: 4 * i
    rows = []
    for i in range(m):
        h = X[i + 1] - X[i]
        rows.append(({A(i): Fr(1)}, Y[i]))
        rows.append(({A(i): Fr(1), A(i) + 1: h, A(i) + 2: h * h, A(i) + 3: h ** 3}, Y[i + 1]))
        if i + 1 < m:
            rows.append(({A(i) + 1: Fr(1), A(i) + 2: 2 * h, A(i) + 3: 3 * h * h, A(i + 1) + 1: Fr(-1)}, Fr(0)))
            rows.append(({A(i) + 2: Fr(2), A(i) + 3: 6 * h, A(i + 1) + 2: Fr(-2)}, Fr(0)))
    rows.append(({A(0) + 2: Fr(2)}, Fr(0)))
    h = X[m] - X[m - 1]
    rows.append(({A(m - 1) + 2: Fr(2), A(m - 1) + 3: 6 * h}, Fr(0)))
    if m == 1:                                   # a single piece: the two end conditions force c = d = 0
        pass
    sol = _solve_sparse(rows, 4 * m)
    return X, [sol[4 * i:4 * i + 4] for i in range(m)]


def natural_spline(xs, ys, queries):
    X, P = _pieces(xs, ys)
    out = []
    for q in queries:
        t = Fr(q)
        if t < X[0] or t > X[-1]:
            out.append(None)
            continue
        i = min(bisect_right(X, t) - 1, len(X) - 2)
        a, b, c, d = P[i]
        s = t - X[i]
        out.append(float(a + b * s + c * s * s + d * s ** 3))
    return out


def spline_integral(xs, ys):
    X, P = _pieces(xs, ys)
    total = Fr(0)
    for i, (a, b, c, d) in enumerate(P):
        h = X[i + 1] - X[i]
        total += a * h + b * h ** 2 / 2 + c * h ** 3 / 3 + d * h ** 4 / 4
    return float(total)
