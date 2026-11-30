"""Independent oracle for Longstaff-Schwartz, in exact rational arithmetic.

The regressions are solved exactly over fractions.Fraction with the UNSCALED basis 1, S, S^2 (the same span as
1, S/K, (S/K)^2, so the fitted values are identical in exact arithmetic); the normal equations are solved by
Gauss-Jordan elimination over the rationals. Discount factors are products of the dyadic rational
Fraction(e^{-r dt}) (the float), and each path's cash flow is re-discounted from its stopping date at every step
rather than carried along. Exercise compares intrinsic and fitted continuation exactly. check() tests that the
out-of-sample value is below the in-sample one on average."""
import math
import random
from fractions import Fraction as Fr


def _solve(A, b):
    n = len(A)
    M = [row[:] + [v] for row, v in zip(A, b)]
    for c in range(n):
        p = next(i for i in range(c, n) if M[i][c] != 0)
        M[c], M[p] = M[p], M[c]
        for i in range(n):
            if i != c and M[i][c] != 0:
                f = M[i][c] / M[c][c]
                M[i] = [a - f * bb for a, bb in zip(M[i], M[c])]
    return [M[i][n] / M[i][i] for i in range(n)]


def _run(K, r, dt, paths):
    K = Fr(K)
    P = [[Fr(x) for x in p] for p in paths]
    d = Fr(math.exp(-r * dt))
    N = len(P[0])
    stop = [N if K - p[-1] > 0 else 0 for p in P]
    coef = {}
    for j in range(N - 1, 0, -1):
        itm = [i for i in range(len(P)) if K - P[i][j - 1] > 0]
        if len({P[i][j - 1] for i in itm}) < 3:
            continue
        X = [P[i][j - 1] for i in itm]
        Y = [(K - P[i][stop[i] - 1]) * d ** (stop[i] - j) if stop[i] else Fr(0) for i in itm]
        A = [[sum(x ** (a + b) for x in X) for b in range(3)] for a in range(3)]
        rhs = [sum(y * x ** a for x, y in zip(X, Y)) for a in range(3)]
        c = _solve(A, rhs)
        coef[j] = c
        for i, x in zip(itm, X):
            if K - x > c[0] + c[1] * x + c[2] * x * x:
                stop[i] = j
    return P, stop, coef, d


def _mean_value(K, P, stop, d):
    return sum((Fr(K) - P[i][s - 1]) * d ** s for i, s in enumerate(stop) if s) / len(P)


def lsm_put(S0, K, r, dt, paths):
    P, stop, _, d = _run(K, r, dt, paths)
    return float(max(Fr(K) - Fr(S0), _mean_value(K, P, stop, d)))


def lsm_stopping(S0, K, r, dt, paths):
    return _run(K, r, dt, paths)[1]


def lsm_out_of_sample(S0, K, r, dt, train, test):
    _, _, coef, d = _run(K, r, dt, train)
    Kf = Fr(K)
    N = len(test[0])
    tot = Fr(0)
    for p in test:
        p = [Fr(x) for x in p]
        for j in range(1, N + 1):
            ex = Kf - p[j - 1]
            if ex <= 0:
                continue
            c = coef.get(j)
            if j == N or (c is not None and ex > c[0] + c[1] * p[j - 1] + c[2] * p[j - 1] ** 2):
                tot += ex * d ** j
                break
    return float(tot / len(test))


def check(ref):
    fails = []
    rng = random.Random(4)

    def gbm(M):
        out = []
        for _ in range(M):
            s, p = 40.0, []
            for _ in range(10):
                s *= math.exp((0.06 - 0.02) * 0.1 + 0.2 * math.sqrt(0.1) * rng.gauss(0, 1))
                p.append(s)
            out.append(p)
        return out
    ins, oos = 0.0, 0.0
    for _ in range(5):
        tr, te = gbm(200), gbm(200)
        ins += ref["lsm_put"](40, 40, 0.06, 0.1, tr)
        oos += ref["lsm_out_of_sample"](40, 40, 0.06, 0.1, tr, te)
    if not oos < ins:
        fails.append(f"out-of-sample value {oos / 5} not below in-sample {ins / 5}")
    return fails
