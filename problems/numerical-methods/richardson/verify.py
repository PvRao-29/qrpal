"""Independent oracle for richardson.

- richardson: no tableau. The extrapolated value is the A in the n-by-n linear system
      A_i = A + sum_{k=1}^{n-1} c_k (r^-i)^(p + (k-1) q),   i = 0..n-1,
  solved exactly by Gaussian elimination in fractions (the inputs taken at their exact binary values; h = 1 is
  used as the base step, which only rescales the c_k).
- extrapolated_derivative: the central differences in 50-digit decimals (exp and log from Decimal, the others by
  their Taylor or arctangent series), then the same linear system, in decimals.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as Fr


def _solve(M, v, zero, one):
    n = len(v)
    A = [row[:] + [b] for row, b in zip(M, v)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(A[r][col]))
        A[col], A[piv] = A[piv], A[col]
        for r in range(col + 1, n):
            f = A[r][col] / A[col][col]
            if f != zero:
                A[r] = [a - f * b for a, b in zip(A[r], A[col])]
    x = [zero] * n
    for r in range(n - 1, -1, -1):
        x[r] = (A[r][n] - sum(A[r][c] * x[c] for c in range(r + 1, n))) / A[r][r]
    return x


def _extrapolate(vals, r, p, q, one):
    n = len(vals)
    M = [[one] + [(one / r ** i) ** (p + (k - 1) * q) for k in range(1, n)] for i in range(n)]
    return _solve(M, vals, one - one, one)[0]


def richardson(estimates, ratio, p, q):
    if not estimates:
        return None
    return float(_extrapolate([Fr(e) for e in estimates], Fr(ratio), p, q, Fr(1)))


PI = D("3.14159265358979323846264338327950288419716939937510582097494459")


def _sin(x):
    x = x % (2 * PI)
    term, s, k = x, x, 1
    while abs(term) > D("1e-60"):
        term = -term * x * x / ((k + 1) * (k + 2))
        s += term
        k += 2
    return s


def _atan(x):
    if x < 0:
        return -_atan(-x)
    if x > 1:
        return PI / 2 - _atan(1 / x)
    if x > D("0.4"):                                  # halve the angle: atan x = 2 atan(x / (1 + sqrt(1 + x^2)))
        return 2 * _atan(x / (1 + (1 + x * x).sqrt()))
    term, s, k = x, x, 1
    while abs(term) > D("1e-60"):
        term = -term * x * x
        k += 2
        s += term / k
    return s


def _f(name, x):
    if name == "exp":
        return x.exp()
    if name == "log":
        return x.ln()
    if name == "sqrt":
        return x.sqrt()
    if name == "sin":
        return _sin(x)
    if name == "atan":
        return _atan(x)
    if name == "cosh":
        return (x.exp() + (-x).exp()) / 2
    raise ValueError(name)


def extrapolated_derivative(name, x, h, levels):
    with localcontext() as c:
        c.prec = 50
        X, H = D(x), D(h)
        ds = [(_f(name, X + H / 2 ** k) - _f(name, X - H / 2 ** k)) / (2 * H / 2 ** k) for k in range(levels)]
        return float(_extrapolate(ds, D(2), 2, 2, D(1)))
