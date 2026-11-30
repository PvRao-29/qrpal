"""Independent oracle for logistic: the loss from its definition, derivatives by finite differences, 100 digits.

L(b) = mean of -[y log p + (1 - y) log(1 - p)], p = 1 / (1 + e^-z), with 1 - p written as e^-z / (1 + e^-z); the
decimal exponent range is wide enough that e^-1000 needs no special treatment. The gradient is a central difference
of L (step 1e-30) and Newton's Hessian a second difference of L (step 1e-20), so neither the formula X'(p - y)/n
nor the weights p(1 - p) are used; each Newton step solves H d = g by Gauss-Jordan.
"""
from decimal import Decimal as D, localcontext


def _d(v):
    return D(repr(float(v)))


def _loss(X, y, b):
    total = D(0)
    for row, yi in zip(X, y):
        z = sum(_d(x) * bj for x, bj in zip(row, b))
        e = (-z).exp()
        p, q = 1 / (1 + e), e / (1 + e)
        total -= (_d(yi) * p.ln() if yi else 0) + ((1 - _d(yi)) * q.ln() if yi != 1 else 0)
    return total / len(X)


def _grad(X, y, b, h):
    g = []
    for j in range(len(b)):
        bp, bm = b[:], b[:]
        bp[j] += h
        bm[j] -= h
        g.append((_loss(X, y, bp) - _loss(X, y, bm)) / (2 * h))
    return g



def log_loss_and_gradient(X, y, b):
    with localcontext() as c:
        c.prec = 100
        c.Emin, c.Emax = -10 ** 8, 10 ** 8
        B = [_d(v) for v in b]
        return [float(_loss(X, y, B)), [float(v) + 0.0 for v in _grad(X, y, B, D("1e-30"))]]


def newton_fit(X, y, steps):
    with localcontext() as c:
        c.prec = 100
        c.Emin, c.Emax = -10 ** 8, 10 ** 8
        p = len(X[0])
        b, h = [D(0)] * p, D("1e-20")
        for _ in range(steps):
            g = _grad(X, y, b, D("1e-30"))
            H = []
            for j in range(p):
                row = []
                for k in range(p):
                    def L(dj, dk):
                        bb = b[:]
                        bb[j] += dj
                        bb[k] += dk
                        return _loss(X, y, bb)
                    row.append((L(h, h) - L(h, -h) - L(-h, h) + L(-h, -h)) / (4 * h * h))
                H.append(row)
            M = [H[i] + [g[i]] for i in range(p)]
            for col in range(p):
                piv = max(range(col, p), key=lambda r: abs(M[r][col]))
                M[col], M[piv] = M[piv], M[col]
                dv = M[col][col]
                M[col] = [v / dv for v in M[col]]
                for r in range(p):
                    if r != col:
                        f = M[r][col]
                        M[r] = [v - f * w for v, w in zip(M[r], M[col])]
            b = [bj - M[j][p] for j, bj in enumerate(b)]
        return [float(v) for v in b]


TOLERANCE = {"rtol": 1e-6, "atol": 1e-9}


def covers(t):
    return len(t["args"][0]) <= 200
