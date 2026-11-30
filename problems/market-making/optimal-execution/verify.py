"""Independent oracle for optimal-execution: the first-order conditions as a linear system, no closed form.

dJ/dx_k = 0 for the interior holdings gives  -eta x_{k-1} + (2 eta + lam sigma^2) x_k - eta x_{k+1} = 0,
k = 1..N-1, with x_0 = X and x_N = 0 (J is a positive definite quadratic, so this is its minimum). Solved by the
Thomas algorithm, exactly for N <= 300 and in 60-digit decimals beyond. The two costs are direct sums over the
schedule; TWAP's are summed over its literal schedule x_k = X (1 - k / N).
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _num(N):
    return (lambda v: F(repr(v)) if isinstance(v, float) else F(v)) if N <= 300 else (lambda v: D(repr(float(v))))


def _schedule(X, N, eta, sigma, lam):
    cv = _num(N)
    Xq, e, s, l = cv(X), cv(eta), cv(sigma), cv(lam)
    m = N - 1
    if m == 0:
        return [Xq, Xq * 0]
    diag = [2 * e + l * s * s] * m
    rhs = [Xq * 0] * m
    rhs[0] = e * Xq                              # the known x_0 moves to the right-hand side
    for k in range(1, m):
        w = -e / diag[k - 1]
        diag[k] = diag[k] - w * (-e)
        rhs[k] = rhs[k] - w * rhs[k - 1]
    x = [Xq * 0] * m
    x[-1] = rhs[-1] / diag[-1]
    for k in range(m - 2, -1, -1):
        x[k] = (rhs[k] + e * x[k + 1]) / diag[k]
    return [Xq] + x + [Xq * 0]


def _run(fn, N):
    if N <= 300:
        return fn()
    with localcontext() as c:
        c.prec = 60
        return fn()


def optimal_schedule(X, N, eta, sigma, lam):
    return _run(lambda: [float(v) for v in _schedule(X, N, eta, sigma, lam)], N)


def _costs(x, eta, sigma, cv):
    e, s = cv(eta), cv(sigma)
    impact = e * sum((x[k - 1] - x[k]) ** 2 for k in range(1, len(x)))
    var = s * s * sum(v * v for v in x[1:])
    return [float(impact), float(var)]


def schedule_cost(X, N, eta, sigma, lam):
    return _run(lambda: _costs(_schedule(X, N, eta, sigma, lam), eta, sigma, _num(N)), N)


def twap_cost(X, N, eta, sigma):
    def go():
        cv = _num(N)
        Xq = cv(X)
        x = [Xq * (N - k) / N for k in range(N + 1)]
        return _costs(x, eta, sigma, cv)
    return _run(go, N)
