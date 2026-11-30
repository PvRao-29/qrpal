"""Independent oracle for martingale-stopping: first-step equations for the first two moments, no martingales.

On positions -b < k < a (barriers absorb with tau = 0):
    m_k = 1 + p m_{k+1} + q m_{k-1}                                     (E[tau] from k)
    s_k = 1 + 2 (p m_{k+1} + q m_{k-1}) + p s_{k+1} + q s_{k-1}         (E[tau^2] from k: tau = 1 + tau')
Two tridiagonal systems solved exactly in fractions; Var(tau) = s_0 - m_0^2. Covers a + b <= 2000 (the system the
statement rules out for barriers 10^7 away).
"""
from fractions import Fraction as F


def _tri(n, p, rhs):
    """Solve x_k - p x_{k+1} - q x_{k-1} = rhs_k for k = 0..n-1 with zero boundary values."""
    q = 1 - p
    diag, r = [F(1)] * n, list(rhs)
    for k in range(1, n):
        w = -q / diag[k - 1]
        diag[k] -= w * (-p)
        r[k] -= w * r[k - 1]
    x = [F(0)] * n
    x[-1] = r[-1] / diag[-1]
    for k in range(n - 2, -1, -1):
        x[k] = (r[k] + p * x[k + 1]) / diag[k]
    return x


def _var(a, b, p):
    p = F(p)
    q = 1 - p
    n = a + b - 1                       # interior positions -b+1 .. a-1, index k + b - 1
    if n == 0:
        return F(0)
    m = _tri(n, p, [F(1)] * n)
    mm = lambda i: m[i] if 0 <= i < n else F(0)
    rhs = [1 + 2 * (p * mm(i + 1) + q * mm(i - 1)) for i in range(n)]
    s = _tri(n, p, rhs)
    i0 = b - 1
    return s[i0] - m[i0] ** 2


def exit_time_variance(a, b):
    return float(_var(a, b, F(1, 2)))


def biased_exit_time_variance(a, b, p):
    return float(_var(a, b, p))


def covers(t):
    return t["args"][0] + t["args"][1] <= 2000
