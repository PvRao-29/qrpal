"""Tracking error, information ratio, and the best active bet.

Active weights x = w - b. Ex ante: TE = sqrt(x' S x), IR = mu'x / TE (scale invariant in x).
Best active portfolio: maximise mu'x subject to 1'x = 0 and x' S x = te^2. Lagrange: mu - l 1 = 2k S x, so
x is proportional to S^-1 (mu - l 1), and 1'x = 0 forces l = (1'S^-1 mu)/(1'S^-1 1) = m0, the mean of the
global minimum-variance portfolio. So x* = te * S^-1 mt / sqrt(mt' S^-1 mt) with mt = mu - m0 1, and the best
IR is sqrt(mt' S^-1 mt) = sqrt(c - b^2/a): the zero-sum constraint removes the part of mu that is a constant
(a constant expected return is earned by the benchmark already and cannot be captured by a zero-sum bet).

Ex post: the active return series d_t = r_t - rb_t; TE = sample sd (divisor n - 1) times sqrt(P);
IR = mean / sd times sqrt(P).

Time O(n^2) for TE and IR, O(n^3) for the best active bet (Cholesky), O(T) ex post.
"""
import math


def _quad(x, cov):
    n = len(x)
    return sum(x[i] * sum(cov[i][j] * x[j] for j in range(n)) for i in range(n))


def tracking_error(weights, bench, cov):
    x = [w - b for w, b in zip(weights, bench)]
    return math.sqrt(max(_quad(x, cov), 0.0))


def information_ratio(weights, bench, mu, cov):
    x = [w - b for w, b in zip(weights, bench)]
    q = _quad(x, cov)
    bound = sum(abs(x[i]) * math.sqrt(max(cov[i][i], 0.0)) for i in range(len(x))) ** 2
    if q <= 1e-14 * bound:
        return None
    return sum(m * v for m, v in zip(mu, x)) / math.sqrt(q)


def _cholesky(S):
    n = len(S)
    top = max(S[i][i] for i in range(n))
    if top <= 0:
        return None
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = S[i][j] - sum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                if s <= 1e-10 * top:
                    return None
                L[i][i] = math.sqrt(s)
            else:
                L[i][j] = s / L[j][j]
    return L


def _solve(L, b):
    n = len(L)
    y = [0.0] * n
    for i in range(n):
        y[i] = (b[i] - sum(L[i][k] * y[k] for k in range(i))) / L[i][i]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - sum(L[k][i] * x[k] for k in range(i + 1, n))) / L[i][i]
    return x


def best_active(mu, cov, te_target):
    L = _cholesky(cov)
    if L is None or max(mu) - min(mu) < 1e-12:
        return None
    n = len(mu)
    y = _solve(L, [1.0] * n)
    m0 = sum(_solve(L, mu)) / sum(y)
    mt = [m - m0 for m in mu]
    z = _solve(L, mt)
    ir = math.sqrt(sum(p * q for p, q in zip(mt, z)))
    return [te_target * v / ir for v in z]


def realised_tracking(port_returns, bench_returns, periods_per_year):
    d = [p - b for p, b in zip(port_returns, bench_returns)]
    n = len(d)
    if n < 2 or all(v == d[0] for v in d):
        return None
    m = sum(d) / n
    sd = math.sqrt(sum((v - m) ** 2 for v in d) / (n - 1))
    return [sd * math.sqrt(periods_per_year), m / sd * math.sqrt(periods_per_year)]
