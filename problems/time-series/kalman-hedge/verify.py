"""Independent oracle for kalman-hedge: batch conditioning of the joint Gaussian, exactly (no recursion).

Cov(beta_t, beta_s) = p0 + q min(t, s); y_j = beta_j x_j + v_j, so
Cov(y_i, y_j) = x_i x_j (p0 + q min(i, j)) + r [i = j],  Cov(beta_t, y_j) = x_j (p0 + q min(t, j)).
b_t, P_t condition beta_t on y_1..y_t; the innovation of y_t uses the exact conditional mean and variance of y_t
given y_1..y_{t-1} (a Schur complement). Square roots at 40 digits. That covers series of up to 25 pairs.

Longer series use the information (precision) form of Bayes' rule instead of the gain form of the reference, in
50-digit decimals: with prior variance s = P_{t-1} + q, the posterior precision is 1/P_t = 1/s + x_t^2 / r and the
mean is b_t = P_t (b_{t-1} / s + x_t y_t / r) (s = 0: the prior is certain and nothing changes); the innovation is
(y_t - b_{t-1} x_t) / sqrt(x_t^2 s + r).
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _solve(S, b):
    n = len(S)
    if n == 0:
        return []
    G = [S[i][:] + [b[i]] for i in range(n)]
    for col in range(n):
        piv = next(r for r in range(col, n) if G[r][col] != 0)
        G[col], G[piv] = G[piv], G[col]
        inv = 1 / G[col][col]
        G[col] = [v * inv for v in G[col]]
        for r in range(n):
            if r != col and G[r][col] != 0:
                f = G[r][col]
                G[r] = [v - f * w for v, w in zip(G[r], G[col])]
    return [G[i][n] for i in range(n)]


def _setup(y, x, q, r, beta0, p0):
    return [F(v) for v in y], [F(v) for v in x], F(q), F(r), F(beta0), F(p0)


def _S(X, q, r, p0, t):
    return [[X[i] * X[j] * (p0 + q * min(i + 1, j + 1)) + (r if i == j else 0) for j in range(t)] for i in range(t)]


def _information(y, x, q, r, beta0, p0):
    with localcontext() as ctx:
        ctx.prec = 50
        d = lambda v: D(repr(float(v)))
        Q, R, b, P = d(q), d(r), d(beta0), d(p0)
        bs, ps, es = [], [], []
        for yt, xt in zip(y, x):
            Y, X = d(yt), d(xt)
            s = P + Q
            es.append(float((Y - b * X) / (X * X * s + R).sqrt()))
            if s == 0:
                P = D(0)
            else:
                P = 1 / (1 / s + X * X / R)
                b = P * (b / s + X * Y / R)
            bs.append(float(b))
            ps.append(float(P))
        return bs, ps, es


def kalman_beta(y, x, q, r, beta0, p0):
    if len(y) > 25:
        bs, ps, _ = _information(y, x, q, r, beta0, p0)
        return [bs, ps]
    Y, X, q, r, b0, p0 = _setup(y, x, q, r, beta0, p0)
    bs, ps = [], []
    for t in range(1, len(Y) + 1):
        c = [X[j] * (p0 + q * min(t, j + 1)) for j in range(t)]
        w = _solve(_S(X, q, r, p0, t), c)
        dev = [Y[j] - b0 * X[j] for j in range(t)]
        bs.append(float(b0 + sum(wi * di for wi, di in zip(w, dev))))
        ps.append(float(p0 + q * t - sum(wi * ci for wi, ci in zip(w, c))))
    return [bs, ps]


def innovations(y, x, q, r, beta0, p0):
    if len(y) > 25:
        return _information(y, x, q, r, beta0, p0)[2]
    Y, X, q, r, b0, p0 = _setup(y, x, q, r, beta0, p0)
    out = []
    for t in range(1, len(Y) + 1):
        S = _S(X, q, r, p0, t)
        past = t - 1
        c = [S[t - 1][j] for j in range(past)]        # Cov(y_t, y_j), j < t
        w = _solve([row[:past] for row in S[:past]], c)
        dev = [Y[j] - b0 * X[j] for j in range(past)]
        mean = b0 * X[t - 1] + sum(wi * di for wi, di in zip(w, dev))
        var = S[t - 1][t - 1] - sum(wi * ci for wi, ci in zip(w, c))
        e = Y[t - 1] - mean
        with localcontext() as ctx:
            ctx.prec = 40
            out.append(float(D(e.numerator) / D(e.denominator) / (D(var.numerator) / D(var.denominator)).sqrt()))
    return out


