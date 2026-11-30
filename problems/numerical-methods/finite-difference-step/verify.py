"""Independent oracle for finite-difference-step.

- fd_step: minimise the stated error model E(h) numerically, by golden-section search on log h in 50-digit
  decimals over a bracket of 60 decades around the scale (eps F / M)^(1/2) or ^(1/3); no calculus.
- central_derivative: the exact derivative of each function, in 50-digit decimals: e^x, 1/x, 1/(2 sqrt x), cos x
  (by its Taylor series after reducing x modulo 2 pi with a 60-digit pi), 1/(1 + x^2). The reference must be
  within the test's 1e-9 of it.
"""
from decimal import Decimal as D, localcontext

PI = D("3.141592653589793238462643383279502884197169399375105820974944592307816")


def _model(method, F, M, eps, h):
    if method == "forward":
        return M * h / 2 + 2 * eps * F / h
    return M * h * h / 6 + eps * F / h


def fd_step(method, f_abs, deriv_abs, eps):
    with localcontext() as c:
        c.prec = 50
        F, M, e = D(f_abs), D(deriv_abs), D(eps)
        k = D(2) if method == "forward" else D(3)
        mid = ((e * F / M).ln() / k)                      # log of the natural scale
        a, b = mid - 30 * D(10).ln(), mid + 30 * D(10).ln()
        g = (D(5).sqrt() - 1) / 2
        x1, x2 = b - g * (b - a), a + g * (b - a)
        E = lambda t: _model(method, F, M, e, t.exp())
        f1, f2 = E(x1), E(x2)
        for _ in range(300):
            if f1 < f2:
                b, x2, f2 = x2, x1, f1
                x1 = b - g * (b - a)
                f1 = E(x1)
            else:
                a, x1, f1 = x1, x2, f2
                x2 = a + g * (b - a)
                f2 = E(x2)
        h = ((a + b) / 2).exp()
        return [float(h), float(_model(method, F, M, e, h))]


def _cos(x):
    x = x % (2 * PI)
    term, total, k = D(1), D(1), 0
    while abs(term) > D("1e-60"):
        k += 2
        term = -term * x * x / (k * (k - 1))
        total += term
    return total


def central_derivative(name, x, d3):
    with localcontext() as c:
        c.prec = 50
        X = D(x)
        if name == "exp":
            v = X.exp()
        elif name == "log":
            v = 1 / X
        elif name == "sqrt":
            v = 1 / (2 * X.sqrt())
        elif name == "sin":
            v = _cos(X)
        else:
            v = 1 / (1 + X * X)
        return float(v)
