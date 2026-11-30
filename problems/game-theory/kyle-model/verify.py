"""Independent oracle for kyle-model: a FORWARD recursion, shooting on the insider's initial value coefficient, in
90-digit decimals.

Write m_n = a_n lambda_n and k_n = beta_n lambda_n (the share of the remaining variance revealed by auction n). The
equilibrium conditions give k_n = (1 - 2 m_n) / (2 (1 - m_n)), a_(n-1) = 1 / (4 lambda_n (1 - m_n)) and
lambda_n^2 = k_n (1 - k_n) S_(n-1) / s2, which combine into an explicit forward step:
    m_n = (1 - s2 / (4 a_(n-1)^2 S_(n-1))) / 2,   lambda_n = 1 / (4 a_(n-1) (1 - m_n)),   a_n = m_n / lambda_n,
    beta_n = k_n / lambda_n,   S_n = (1 - k_n) S_(n-1).
Start from a guess a_0 and the true S_0, run forwards, and bisect on a_0 until a_N = 0 (the insider's continuation
value is zero after the last auction). The reference instead runs Kyle's backward cubic and shoots on S_N.
The profit is a_0 S_0 + sum_n a_n lambda_n^2 s2.

check(): the reference's equilibrium satisfies the definitions directly. (1) Market efficiency: each lambda_n equals
the regression coefficient beta_n S_(n-1) / (beta_n^2 S_(n-1) + s2), and S_n is the Bayesian posterior variance.
(2) Insider optimality: holding the reference's lambdas fixed, the insider's best linear strategy, found by backward
dynamic programming on quadratic value functions, reproduces its betas. (3) The market maker breaks even: the
insider's profit equals the noise traders' expected loss, sum_n lambda_n s2.
"""
from decimal import Decimal as D, getcontext
import math
import random

getcontext().prec = 90


def _forward(a0, S0, s2, N):
    a, S = a0, S0
    out = {"lambda": [], "beta": [], "var": []}
    extra = D(0)
    for n in range(N):
        q = s2 / (4 * a * a * S)
        m = (1 - q) / 2
        lam = 1 / (4 * a * (1 - m))
        k = (1 - 2 * m) / (2 * (1 - m))
        beta = k / lam
        S = (1 - k) * S
        a_next = m / lam
        extra += a_next * lam * lam * s2
        out["lambda"].append(lam)
        out["beta"].append(beta)
        out["var"].append(S)
        if n < N - 1 and m <= 0:
            return None, out, extra                   # a_n <= 0 too early: a0 too small
        a = a_next
    return m, out, extra


def _solve(var_v, var_u, N):
    S0, s2 = D(repr(float(var_v))), D(repr(float(var_u))) / N
    lo = (s2 / (4 * S0)).sqrt()                       # the one-auction value: too small for N > 1
    hi = lo * 2
    while True:
        m, _, _ = _forward(hi, S0, s2, N)
        if m is not None and m > 0:
            break
        hi *= 2
    if N == 1:
        hi = lo
    for _ in range(320):
        if N == 1:
            break
        mid = (lo + hi) / 2
        m, _, _ = _forward(mid, S0, s2, N)
        if m is None or m < 0:
            lo = mid
        else:
            hi = mid
    a0 = hi
    _, out, extra = _forward(a0, S0, s2, N)
    return {k: [float(x) for x in v] for k, v in out.items()}, float(a0 * S0 + extra)


def kyle_one(var_v, var_u):
    out, profit = _solve(var_v, var_u, 1)
    return {"lambda": out["lambda"][0], "beta": out["beta"][0], "posterior_var": out["var"][0], "profit": profit}


def kyle_auctions(var_v, var_u, N):
    out, profit = _solve(var_v, var_u, N)
    return {"lambda": out["lambda"], "beta": out["beta"], "var": out["var"], "profit": profit}


def check(ref):
    rng = random.Random(31)
    fails = []
    for _ in range(12):
        S0, su, N = rng.uniform(0.1, 10), rng.uniform(0.1, 10), rng.choice([1, 2, 3, 5, 8, 20, 60])
        r = ref["kyle_auctions"](S0, su, N)
        s2 = su / N
        S = S0
        for n in range(N):
            lam, beta = r["lambda"][n], r["beta"][n]
            proj = beta * S / (beta * beta * S + s2)
            post = S - (beta * S) ** 2 / (beta * beta * S + s2)
            if not math.isclose(lam, proj, rel_tol=1e-8) or not math.isclose(r["var"][n], post, rel_tol=1e-8):
                fails.append(f"market maker not efficient at auction {n + 1} (S0={S0}, var_u={su}, N={N})")
                break
            S = post
        a = 0.0                                       # insider's best response to the reference's lambdas
        best = []
        for n in range(N - 1, -1, -1):
            lam = r["lambda"][n]
            best.append((1 - 2 * a * lam) / (2 * lam * (1 - a * lam)))
            a = 1 / (4 * lam * (1 - a * lam))
        best.reverse()
        if any(not math.isclose(x, y, rel_tol=1e-8) for x, y in zip(best, r["beta"])):
            fails.append(f"insider's best response {best[:3]} differs from the betas {r['beta'][:3]}")
        loss = sum(l * s2 for l in r["lambda"])
        if not math.isclose(loss, r["profit"], rel_tol=1e-8):
            fails.append(f"noise traders lose {loss}, insider earns {r['profit']} (S0={S0}, var_u={su}, N={N})")
    return fails
