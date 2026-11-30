"""Longstaff-Schwartz least-squares Monte Carlo for an American (Bermudan) put on given paths.

Exercise dates t_j = j dt, j = 1..N. Work backwards keeping, for each path, its cash flow and the date it is paid.
At j = N the cash flow is the payoff. At each j = N-1, ..., 1:
  - in-the-money paths only (K - S > 0; elsewhere exercise is never optimal and including them distorts the fit);
  - regress the realised continuation value (the path's cash flow discounted back to t_j) on 1, x, x^2, x = S/K,
    by ordinary least squares (normal equations, Gaussian elimination with partial pivoting);
  - exercise where K - S > fitted continuation (strictly), replacing the path's cash flow and date.
A date with fewer than three distinct in-the-money prices has no well-defined fit and is skipped. The price is
the mean discounted cash flow, floored at immediate exercise K - S0 at t_0.
The in-sample estimate is biased high (the rule is fitted to the paths it is evaluated on); applying the fitted
rule to independent paths gives a low-biased estimate (the follow-up).

Time O(M N), space O(M).
"""
import math


def _solve3(A, b):
    M = [row[:] + [v] for row, v in zip(A, b)]
    for c in range(3):
        p = max(range(c, 3), key=lambda i: abs(M[i][c]))
        M[c], M[p] = M[p], M[c]
        for i in range(c + 1, 3):
            f = M[i][c] / M[c][c]
            for k in range(c, 4):
                M[i][k] -= f * M[c][k]
    x = [0.0] * 3
    for i in range(2, -1, -1):
        x[i] = (M[i][3] - sum(M[i][k] * x[k] for k in range(i + 1, 3))) / M[i][i]
    return x


def _fit(xs, ys):
    s = [sum(x ** k for x in xs) for k in range(5)]
    A = [[s[i + j] for j in range(3)] for i in range(3)]
    b = [sum(y * x ** i for x, y in zip(xs, ys)) for i in range(3)]
    return _solve3(A, b)


def _backward(K, r, dt, paths):
    """Returns (cash flow, exercise index) per path and the coefficients used at each date (None if skipped)."""
    N = len(paths[0])
    cf = [max(K - p[-1], 0.0) for p in paths]
    when = [N if c > 0 else 0 for c in cf]
    coefs = [None] * (N + 1)
    for j in range(N - 1, 0, -1):
        itm = [i for i, p in enumerate(paths) if K - p[j - 1] > 0]
        if len({paths[i][j - 1] for i in itm}) < 3:
            continue
        xs = [paths[i][j - 1] / K for i in itm]
        ys = [cf[i] * math.exp(-r * dt * (when[i] - j)) if when[i] else 0.0 for i in itm]
        beta = _fit(xs, ys)
        coefs[j] = beta
        for i, x in zip(itm, xs):
            if K - paths[i][j - 1] > beta[0] + beta[1] * x + beta[2] * x * x:
                cf[i], when[i] = K - paths[i][j - 1], j
    return cf, when, coefs


def _value(cf, when, r, dt):
    return sum(c * math.exp(-r * dt * w) for c, w in zip(cf, when)) / len(cf)


def lsm_put(S0, K, r, dt, paths):
    cf, when, _ = _backward(K, r, dt, paths)
    return max(K - S0, _value(cf, when, r, dt))


def lsm_stopping(S0, K, r, dt, paths):
    return _backward(K, r, dt, paths)[1]


def lsm_out_of_sample(S0, K, r, dt, train, test):
    coefs = _backward(K, r, dt, train)[2]
    N = len(test[0])
    tot = 0.0
    for p in test:
        for j in range(1, N + 1):
            ex = K - p[j - 1]
            if ex <= 0:
                continue
            if j == N:
                tot += ex * math.exp(-r * dt * j)
                break
            b = coefs[j]
            x = p[j - 1] / K
            if b is not None and ex > b[0] + b[1] * x + b[2] * x * x:
                tot += ex * math.exp(-r * dt * j)
                break
    return tot / len(test)
