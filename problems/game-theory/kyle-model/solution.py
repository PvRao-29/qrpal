"""The Kyle model: one auction in closed form, N auctions by Kyle's backward recursion and shooting.

One auction. Insider trades x = beta (v - p0); the market maker sees y = x + u and sets p = p0 + lambda y with
lambda = Cov(v, y) / Var(y) = beta S0 / (beta^2 S0 + s2) (S0 = Var v, s2 = Var u). Given lambda, the insider maximises
E[(v - p0 - lambda (x + u)) x] = (d - lambda x) x with d = v - p0, so x = d / (2 lambda): beta = 1 / (2 lambda).
Together: beta = sqrt(s2 / S0), lambda = sqrt(S0 / s2) / 2. The posterior variance is S0 (1 - lambda beta) = S0 / 2
and the insider's expected profit is E[d^2] / (4 lambda) = sqrt(S0 s2) / 2.

N auctions, noise variance s2 = var_u / N in each. The insider's value before auction n is a_(n-1) d^2 + c_(n-1)
(d = v - p_(n-1)). Maximising (d - lambda x) x + a_n [(d - lambda x)^2 + lambda^2 s2] gives
    beta_n = (1 - 2 a_n lambda_n) / (2 lambda_n (1 - a_n lambda_n)),
    a_(n-1) = 1 / (4 lambda_n (1 - a_n lambda_n)),     c_(n-1) = c_n + a_n lambda_n^2 s2,
and the market maker's projection gives lambda_n = beta_n S_n / s2 with S_n = (1 - beta_n lambda_n) S_(n-1).
Terminal a_N = c_N = 0. Going backwards from a guess of S_N: eliminating beta_n, lambda_n is the unique root in
(0, 1 / (2 a_n)) of the cubic 2 s2 lambda^2 (1 - a_n lambda) = (1 - 2 a_n lambda) S_n (bisection); then
S_(n-1) = S_n / (1 - beta_n lambda_n). The implied S_0 increases with the guess S_N, so bisect on S_N until it
matches the true S_0. Expected profit a_0 S_0 + c_0.

Time O(N * B) with B bisection steps (two nested bisections of ~200 steps), space O(N).
"""
import math


def kyle_one(var_v, var_u):
    lam = math.sqrt(var_v / var_u) / 2
    beta = math.sqrt(var_u / var_v)
    return {"lambda": lam, "beta": beta, "posterior_var": var_v / 2, "profit": math.sqrt(var_v * var_u) / 2}


def _lambda_root(a, S, s2):
    hi = 1e300 if a == 0 else 1 / (2 * a)
    if a == 0:                                     # last auction: 2 s2 lambda^2 = S
        return math.sqrt(S / (2 * s2))
    lo = 0.0
    g = lambda L: 2 * s2 * L * L * (1 - a * L) - (1 - 2 * a * L) * S
    for _ in range(200):
        mid = (lo + hi) / 2
        if g(mid) < 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def _backward(SN, N, s2):
    a, c, S = 0.0, 0.0, SN
    lams, betas, vars_ = [], [], []
    for _ in range(N):
        lam = _lambda_root(a, S, s2)
        beta = (1 - 2 * a * lam) / (2 * lam * (1 - a * lam))
        lams.append(lam)
        betas.append(beta)
        vars_.append(S)
        c = c + a * lam * lam * s2
        a = 1 / (4 * lam * (1 - a * lam))
        S = S / (1 - beta * lam)
    return S, a, c, lams[::-1], betas[::-1], vars_[::-1]


def kyle_auctions(var_v, var_u, N):
    s2 = var_u / N
    lo, hi = 0.0, var_v
    for _ in range(200):
        mid = (lo + hi) / 2
        if _backward(mid, N, s2)[0] < var_v:
            lo = mid
        else:
            hi = mid
    S0, a0, c0, lams, betas, vars_ = _backward((lo + hi) / 2, N, s2)
    return {"lambda": lams, "beta": betas, "var": vars_, "profit": a0 * var_v + c0}
