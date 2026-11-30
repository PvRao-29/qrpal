"""Independent oracle for tridiagonal: exact rational arithmetic, never the Thomas recurrences.

- n <= 60: build the dense matrix and solve by Gauss-Jordan elimination in fractions (any nonzero pivot).
- larger n: the "shooting" recurrence. Treat x_0 (and, for the cyclic system, x_{n-1}) as unknown parameters,
  solve each row for the next unknown (x_{i+1} = (rhs_i - sub x_{i-1} - diag_i x_i) / sup_i), so every x_i is an
  affine function of the parameters, and fix the parameters from the remaining one or two equations. In floating
  point this recurrence is violently unstable (errors grow like |diag/sup|^i); it is run in decimal arithmetic
  with enough digits to absorb that growth (estimated from the data), and repeated with twice as many digits:
  the two runs must agree, or the oracle raises.
A singular matrix (no nonzero pivot available) returns None for both thomas and tridiag_pivoted, which matches the
reference only on the tests whose matrices are exactly singular; thomas's own zero-pivot case is handled exactly
as the problem defines it (elimination without pivoting, in fractions).
"""
from fractions import Fraction as Fr


def _dense(rows, rhs):
    n = len(rhs)
    A = [[Fr(v) for v in row] + [Fr(b)] for row, b in zip(rows, rhs)]
    for c in range(n):
        p = next((r for r in range(c, n) if A[r][c] != 0), None)
        if p is None:
            return None
        A[c], A[p] = A[p], A[c]
        pv = A[c][c]
        A[c] = [v / pv for v in A[c]]
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = A[r][c]
                A[r] = [u - f * v for u, v in zip(A[r], A[c])]
    return [float(A[i][n]) for i in range(n)]


def _shoot(sub, diag, sup, rhs, cyclic):
    import math
    from decimal import Decimal, localcontext
    n = len(diag)
    growth = sum(math.log10(2 + (abs(d) + abs(a)) / abs(c)) for d, a, c in zip(diag, list(sub) + [0.0], sup))
    digits = 2 * int(growth) + 100
    with localcontext() as ctx:
        ctx.prec = digits
        one = _shoot_in(sub, diag, sup, rhs, cyclic, Decimal)
        ctx.prec = 2 * digits
        two = _shoot_in(sub, diag, sup, rhs, cyclic, Decimal)
    if any(abs(a - b) > 1e-15 * max(1.0, abs(b)) for a, b in zip(one, two)):
        raise ArithmeticError("shooting did not converge in precision")
    return two


def _shoot_in(sub, diag, sup, rhs, cyclic, F):
    n = len(diag)
    # x_i = (c, ks, kr): c + ks * s + kr * r with s = x_0, r = x_{n-1} (r only used when cyclic)
    xs = [(F(0), F(1), F(0))]
    lo = (lambda i: F(sub[i])) if cyclic else (lambda i: F(sub[i - 1]))
    corner_left = F(sub[0]) if cyclic else F(0)                # coefficient of x_{n-1} in row 0
    r0 = [F(rhs[0]), -F(diag[0]), -corner_left]
    s0 = F(sup[0])
    xs.append((r0[0] / s0, r0[1] / s0, r0[2] / s0))
    for i in range(1, n - 1):
        a, b = xs[i - 1], xs[i]
        li, di, si = lo(i), F(diag[i]), F(sup[i])
        xs.append(tuple(((F(rhs[i]) if k == 0 else 0) - li * a[k] - di * b[k]) / si for k in range(3)))
    if not cyclic:
        a, b = xs[n - 2], xs[n - 1]
        li, di = lo(n - 1), F(diag[n - 1])
        # li x_{n-2} + di x_{n-1} = rhs
        coef = li * a[1] + di * b[1]
        const = li * a[0] + di * b[0]
        s = (F(rhs[n - 1]) - const) / coef
        return [float(x[0] + x[1] * s) for x in xs]
    # cyclic: equation 1: the propagated x_{n-1} equals r; equation 2: the last row, with x_0 = s
    e = xs[n - 1]
    A1 = [e[1], e[2] - 1, -e[0]]                                # e1 s + (e2 - 1) r = -e0
    a, b = xs[n - 2], xs[n - 1]
    li, di, si = lo(n - 1), F(diag[n - 1]), F(sup[n - 1])
    # li x_{n-2} + di * r + si * s = rhs_{n-1}
    A2 = [li * a[1] + si, li * a[2] + di, F(rhs[n - 1]) - li * a[0]]
    det = A1[0] * A2[1] - A1[1] * A2[0]
    s = (A1[2] * A2[1] - A1[1] * A2[2]) / det
    r = (A1[0] * A2[2] - A1[2] * A2[0]) / det
    out = [x[0] + x[1] * s + x[2] * r for x in xs[:n - 1]] + [r]
    return [float(v) for v in out]


def _rows(sub, diag, sup, cyclic):
    n = len(diag)
    M = [[0.0] * n for _ in range(n)]
    for i in range(n):
        M[i][i] = diag[i]
        if cyclic:
            M[i][(i - 1) % n] += sub[i]
            M[i][(i + 1) % n] += sup[i]
        else:
            if i > 0:
                M[i][i - 1] = sub[i - 1]
            if i < n - 1:
                M[i][i + 1] = sup[i]
    return M


def _thomas_exact(sub, diag, sup, rhs):
    """Elimination without pivoting in fractions: False exactly when a pivot is zero. A strictly row-dominant
    matrix never has a zero pivot, so large ones are decided by that exact test instead."""
    n = len(diag)
    if n > 60:
        row = lambda i: (abs(sub[i - 1]) if i else 0) + (abs(sup[i]) if i < n - 1 else 0)
        if all(abs(diag[i]) > row(i) for i in range(n)):
            return True
    d = [Fr(diag[0])]
    if d[0] == 0:
        return False
    for i in range(1, n):
        d.append(Fr(diag[i]) - Fr(sub[i - 1]) / d[i - 1] * Fr(sup[i - 1]))
        if d[i] == 0:
            return False
    return True


def thomas(sub, diag, sup, rhs):
    if not _thomas_exact(sub, diag, sup, rhs):
        return None
    return tridiag_pivoted(sub, diag, sup, rhs)


def tridiag_pivoted(sub, diag, sup, rhs):
    n = len(diag)
    if n == 1:
        return None if diag[0] == 0 else [float(Fr(rhs[0]) / Fr(diag[0]))]
    if n <= 60:
        return _dense(_rows(sub, diag, sup, False), rhs)
    k = next((i for i, v in enumerate(sup) if v == 0), None)
    if k is not None:
        # sup[k] = 0: rows 0..k involve only x_0..x_k; solve them, then move the known x_k to the right-hand side
        head = tridiag_pivoted(sub[:k], diag[:k + 1], sup[:k], rhs[:k + 1])
        if head is None:
            return None
        rest_rhs = [float(Fr(rhs[k + 1]) - Fr(sub[k]) * Fr(head[-1]))] + list(rhs[k + 2:])
        tail = tridiag_pivoted(sub[k + 1:], diag[k + 1:], sup[k + 1:], rest_rhs)
        return None if tail is None else head + tail
    return _shoot(sub, diag, sup, rhs, False)


def cyclic_tridiag(sub, diag, sup, rhs):
    if len(diag) <= 60:
        return _dense(_rows(sub, diag, sup, True), rhs)
    return _shoot(sub, diag, sup, rhs, True)
