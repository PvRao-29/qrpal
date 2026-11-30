"""Natural cubic spline through (x_i, y_i).

Unknowns: the second derivatives M_i = S''(x_i). On [x_i, x_{i+1}] (width h_i) S'' is linear between M_i and
M_{i+1}; integrating twice and matching y_i, y_{i+1} gives
    S(t) = M_i (x_{i+1} - t)^3 / (6 h_i) + M_{i+1} (t - x_i)^3 / (6 h_i)
         + (y_i / h_i - M_i h_i / 6)(x_{i+1} - t) + (y_{i+1} / h_i - M_{i+1} h_i / 6)(t - x_i).
Continuity of S' at each interior knot gives one equation per knot,
    h_{i-1} M_{i-1} + 2 (h_{i-1} + h_i) M_i + h_i M_{i+1} = 6 [(y_{i+1} - y_i) / h_i - (y_i - y_{i-1}) / h_{i-1}],
and "natural" means M_0 = M_{n-1} = 0. The system is tridiagonal and strictly diagonally dominant, so the Thomas
algorithm (elimination without pivoting) is stable. Evaluate by binary search for the interval.

Integral: integrating S over [x_i, x_{i+1}] gives h_i (y_i + y_{i+1}) / 2 - h_i^3 (M_i + M_{i+1}) / 24.

Time O(n) to build, O(log n) per query; space O(n).
"""
from bisect import bisect_right


def _second_derivatives(xs, ys):
    n = len(xs)
    M = [0.0] * n
    if n < 3:
        return M
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    m = n - 2                                    # unknowns M_1 .. M_{n-2}
    diag = [2.0 * (h[i] + h[i + 1]) for i in range(m)]
    rhs = [6.0 * ((ys[i + 2] - ys[i + 1]) / h[i + 1] - (ys[i + 1] - ys[i]) / h[i]) for i in range(m)]
    for i in range(1, m):                        # forward elimination: sub-diagonal h[i], super-diagonal h[i]
        w = h[i] / diag[i - 1]
        diag[i] -= w * h[i]
        rhs[i] -= w * rhs[i - 1]
    sol = [0.0] * m
    sol[-1] = rhs[-1] / diag[-1]
    for i in range(m - 2, -1, -1):
        sol[i] = (rhs[i] - h[i + 1] * sol[i + 1]) / diag[i]
    M[1:-1] = sol
    return M


def natural_spline(xs: list, ys: list, queries: list) -> list:
    M = _second_derivatives(xs, ys)
    out = []
    for t in queries:
        if t < xs[0] or t > xs[-1]:
            out.append(None)
            continue
        i = min(bisect_right(xs, t) - 1, len(xs) - 2)
        h = xs[i + 1] - xs[i]
        a, b = xs[i + 1] - t, t - xs[i]
        out.append(M[i] * a ** 3 / (6 * h) + M[i + 1] * b ** 3 / (6 * h)
                   + (ys[i] / h - M[i] * h / 6) * a + (ys[i + 1] / h - M[i + 1] * h / 6) * b)
    return out


def spline_integral(xs: list, ys: list) -> float:
    M = _second_derivatives(xs, ys)
    total = 0.0
    for i in range(len(xs) - 1):
        h = xs[i + 1] - xs[i]
        total += h * (ys[i] + ys[i + 1]) / 2 - h ** 3 * (M[i] + M[i + 1]) / 24
    return total
