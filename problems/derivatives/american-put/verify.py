"""Independent oracle for the American put, in 40-digit decimals.

Small trees (n <= 14): the tree is NOT recombined. Every one of the 2^n paths is a separate node sequence, and the
optimal stopping value is computed on the full binary tree of histories (a node is identified by its path, and
its price is rebuilt from the path's up and down moves). Exercise decisions are recorded per history; the boundary
at step i is the largest price over all histories that exercise there. This checks the recombination, the
indexing of nodes and the exercise test of the reference.
Large trees: a recombining induction in decimals over a dict keyed by (ups, downs), prices from S u^ups d^downs.
The European value for the premium: the binomial sum with exact binomial coefficients.
check() tests that the American put is at least the European put and the intrinsic value, that it increases with
the strike and the volatility, and that the boundary lies below the strike."""
import math
from decimal import Decimal, Context, localcontext

CTX = Context(prec=40)


def _params(S, K, T, r, q, sigma, n):
    S, K, T, r, q, sig = map(Decimal, (S, K, T, r, q, sigma))
    dt = T / n
    u = (sig * dt.sqrt()).exp()
    d = 1 / u
    p = (((r - q) * dt).exp() - d) / (u - d)
    return S, K, T, r, u, d, p, (-r * dt).exp()


def _paths(S, K, T, r, q, sigma, n):
    S, K, T, r, u, d, p, disc = _params(S, K, T, r, q, sigma, n)
    if not 0 < p < 1:
        return None, None
    best = [None] * n

    def value(i, ups, downs):
        x = S * u ** ups * d ** downs
        ex = K - x
        if i == n:
            return max(ex, Decimal(0))
        cont = disc * (p * value(i + 1, ups + 1, downs) + (1 - p) * value(i + 1, ups, downs + 1))
        if ex > cont:
            if best[i] is None or x > best[i]:
                best[i] = x
            return ex
        return cont

    return value(0, 0, 0), best


def _recombining(S, K, T, r, q, sigma, n):
    S, K, T, r, u, d, p, disc = _params(S, K, T, r, q, sigma, n)
    if not 0 < p < 1:
        return None, None
    V = {(a, n - a): max(K - S * u ** a * d ** (n - a), Decimal(0)) for a in range(n + 1)}
    best = [None] * n
    for i in range(n - 1, -1, -1):
        W = {}
        for a in range(i + 1):
            x = S * u ** a * d ** (i - a)
            cont = disc * (p * V[(a + 1, i - a)] + (1 - p) * V[(a, i - a + 1)])
            if K - x > cont:
                W[(a, i - a)] = K - x
                best[i] = x if best[i] is None or x > best[i] else best[i]
            else:
                W[(a, i - a)] = cont
        V = W
    return V[(0, 0)], best


def _solve(S, K, T, r, q, sigma, n):
    return _paths(S, K, T, r, q, sigma, n) if n <= 14 else _recombining(S, K, T, r, q, sigma, n)


def american_put(S, K, T, r, q, sigma, n):
    with localcontext(CTX):
        v, _ = _solve(S, K, T, r, q, sigma, n)
        return None if v is None else float(v)


def exercise_boundary(S, K, T, r, q, sigma, n):
    with localcontext(CTX):
        v, b = _solve(S, K, T, r, q, sigma, n)
        return None if v is None else [None if x is None else float(x) for x in b]


def early_exercise_premium(S, K, T, r, q, sigma, n):
    with localcontext(CTX):
        v, _ = _solve(S, K, T, r, q, sigma, n)
        if v is None:
            return None
        S_, K_, T_, r_, u, d, p, disc = _params(S, K, T, r, q, sigma, n)
        eu = sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) * max(K_ - S_ * u ** j * d ** (n - j), Decimal(0))
                 for j in range(n + 1)) * (-r_ * T_).exp()
        return float(v - eu)


def check(ref):
    fails = []
    for S, K, T, r, q, v, n in ((100, 100, 1, 0.05, 0, 0.2, 200), (80, 100, 2, 0.08, 0.02, 0.3, 300)):
        am = ref["american_put"](S, K, T, r, q, v, n)
        if am < max(K - S, 0) - 1e-12 or ref["early_exercise_premium"](S, K, T, r, q, v, n) < -1e-12:
            fails.append("American put below intrinsic or below European")
        if ref["american_put"](S, K + 1, T, r, q, v, n) < am or ref["american_put"](S, K, T, r, q, v + 0.05, n) < am:
            fails.append("American put not increasing in strike or in volatility")
        b = ref["exercise_boundary"](S, K, T, r, q, v, n)
        if any(x is not None and x >= K for x in b):
            fails.append("boundary at or above the strike")
    return fails
