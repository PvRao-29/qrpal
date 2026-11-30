"""Independent oracle for quadratic-gradient, in exact fractions.

f(x) = x'Ax + b'x is evaluated directly, and differentiated by finite differences, which are exact for a quadratic:
- gradient: [f(x + e_k) - f(x - e_k)] / 2;
- Hessian: f(x + e_k + e_l) - f(x + e_k) - f(x + e_l) + f(x)  (any base point);
- minimiser: positive definiteness of the symmetric part by Sylvester's criterion (every leading principal minor
  strictly positive, exactly; the statement's test cases are clear-cut), then the stationary point grad = 0 solved by
  Cramer's rule. Entries are read as the decimals they are written as.
"""
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _f(A, b, x):
    n = len(x)
    return sum(A[i][j] * x[i] * x[j] for i in range(n) for j in range(n)) + sum(bi * xi for bi, xi in zip(b, x))


def _prep(A, b):
    return [[_q(v) for v in row] for row in A], [_q(v) for v in b]


def _unit(n, k, s=1):
    return [F(s) if i == k else F(0) for i in range(n)]


def _add(*vs):
    return [sum(t) for t in zip(*vs)]


def gradient(A, b, x):
    A, b = _prep(A, b)
    X, n = [_q(v) for v in x], len(x)
    return [float((_f(A, b, _add(X, _unit(n, k))) - _f(A, b, _add(X, _unit(n, k, -1)))) / 2) for k in range(n)]


def _hess(A):
    n = len(A)
    z, b = [F(0)] * n, [F(0)] * n
    f0 = _f(A, b, z)
    return [[_f(A, b, _add(_unit(n, k), _unit(n, l))) - _f(A, b, _unit(n, k)) - _f(A, b, _unit(n, l)) + f0
             for l in range(n)] for k in range(n)]


def hessian(A):
    A, _ = _prep(A, [0] * len(A))
    return [[float(v) for v in row] for row in _hess(A)]


def _det(M):
    n = len(M)
    if n == 1:
        return M[0][0]
    return sum((-1) ** j * M[0][j] * _det([r[:j] + r[j + 1:] for r in M[1:]]) for j in range(n) if M[0][j] != 0)


def minimiser(A, b):
    A, b = _prep(A, b)
    H = _hess(A)                                   # = 2 S
    n = len(A)
    if any(_det([row[:k] for row in H[:k]]) <= 0 for k in range(1, n + 1)):
        return None
    d = _det(H)
    rhs = [-v for v in b]                          # grad = H x + b = 0
    return [float(_det([row[:j] + [rhs[i]] + row[j + 1:] for i, row in enumerate(H)]) / d) for j in range(n)]
