"""Independent oracle for kalman-level: condition the joint Gaussian directly (the batch computation the problem
calls too slow), exactly.

Cov(y_i, y_j) = p0 + q min(i, j) + r [i = j],  Cov(x_t, y_j) = p0 + q min(t, j),  Var(x_t) = p0 + q t,  E = m0.
Then m_t = m0 + c' S^-1 (y - m0),  P_t = Var(x_t) - c' S^-1 c over y_1..y_t (exact elimination), and the
log-likelihood is the multivariate normal log density of y_1..y_n with an exact determinant and quadratic form
(logs at 50 digits). The steady-state gain is found by iterating the variance recursion P <- (1 - K)(P + q),
K = (P + q) / (P + q + r), to its fixed point, not by the closed form. Covers series of up to 30 observations.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F

TWO_PI = 2 * D("3.14159265358979323846264338327950288419716939937510")


def _solve(S, b):
    n = len(S)
    G = [S[i][:] + [b[i]] for i in range(n)]
    det = F(1)
    for col in range(n):
        piv = next(r for r in range(col, n) if G[r][col] != 0)
        if piv != col:
            G[col], G[piv] = G[piv], G[col]
            det = -det
        det *= G[col][col]
        inv = 1 / G[col][col]
        G[col] = [x * inv for x in G[col]]
        for r in range(n):
            if r != col and G[r][col] != 0:
                f = G[r][col]
                G[r] = [x - f * y for x, y in zip(G[r], G[col])]
    return [G[i][n] for i in range(n)], det


def _cov(t, q, r, p0):
    return [[p0 + q * min(i, j) + (r if i == j else 0) for j in range(1, t + 1)] for i in range(1, t + 1)]


def filter_level(ys, q, r, m0, p0):
    q, r, m0, p0 = F(q), F(r), F(m0), F(p0)
    Y, out = [F(y) for y in ys], []
    for t in range(1, len(Y) + 1):
        S = _cov(t, q, r, p0)
        c = [p0 + q * min(t, j) for j in range(1, t + 1)]
        w, _ = _solve(S, c)                       # S^-1 c
        mean = m0 + sum(wi * (yi - m0) for wi, yi in zip(w, Y[:t]))
        var = p0 + q * t - sum(wi * ci for wi, ci in zip(w, c))
        out.append([float(mean), float(var)])
    return out


def log_likelihood(ys, q, r, m0, p0):
    n = len(ys)
    if n == 0:
        return 0.0
    q, r, m0, p0 = F(q), F(r), F(m0), F(p0)
    d = [F(y) - m0 for y in ys]
    a, det = _solve(_cov(n, q, r, p0), d)
    quad = sum(x * y for x, y in zip(a, d))
    with localcontext() as c:
        c.prec = 50
        ld = (D(det.numerator) / D(det.denominator)).ln()
        qd = D(quad.numerator) / D(quad.denominator)
        return float(-(n * TWO_PI.ln() + ld + qd) / 2)


def steady_state_gain(q, r):
    if q == 0:
        return 0.0
    with localcontext() as c:
        c.prec = 50
        Q, R, P = D(repr(float(q))), D(repr(float(r))), D(0)
        for _ in range(200000):
            K = (P + Q) / (P + Q + R)
            nP = (1 - K) * (P + Q)
            if abs(nP - P) < D("1e-45") * max(P, D(1)):
                P = nP
                break
            P = nP
        return float((P + Q) / (P + Q + R))


def covers(t):
    return t["call"] == "steady_state_gain" or len(t["args"][0]) <= 30
