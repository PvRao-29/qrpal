"""American put on a CRR tree, its early-exercise boundary and premium.

Same tree as the European case: dt = T/n, u = e^{sigma sqrt dt}, d = 1/u, p = (e^{(r-q)dt} - d)/(u - d) in (0, 1).
Backward induction with the exercise decision at every node before expiry:
    V_i,j = max(K - S_i,j, e^{-r dt}(p V_{i+1,j+1} + (1 - p) V_{i+1,j})),   S_i,j = S u^{2j - i}.
The node is an exercise node when the intrinsic value is strictly larger than the continuation value. For a put
the exercise nodes at a step are the lowest ones, so the boundary at step i is the largest S_i,j among them.
The premium is the American minus the European price on the same tree.

Time O(n^2), space O(n).
"""
import math


def _tree(S, K, T, r, q, sigma, n):
    dt = T / n
    u = math.exp(sigma * math.sqrt(dt))
    d = 1 / u
    p = (math.exp((r - q) * dt) - d) / (u - d)
    if not 0 < p < 1:
        return None
    return u, math.exp(-r * dt) * p, math.exp(-r * dt) * (1 - p)


def _induct(S, K, T, r, q, sigma, n, american):
    tr = _tree(S, K, T, r, q, sigma, n)
    if tr is None:
        return None, None
    u, a, b = tr
    v = [max(K - S * u ** (2 * j - n), 0.0) for j in range(n + 1)]
    boundary = [None] * n
    for i in range(n - 1, -1, -1):
        v = [a * v[j + 1] + b * v[j] for j in range(i + 1)]
        if american:
            for j in range(i + 1):
                ex = K - S * u ** (2 * j - i)
                if ex > v[j]:
                    v[j] = ex
                    boundary[i] = S * u ** (2 * j - i)       # j increases with the price: keep the largest
    return v[0], boundary


def american_put(S, K, T, r, q, sigma, n):
    return _induct(S, K, T, r, q, sigma, n, True)[0]


def exercise_boundary(S, K, T, r, q, sigma, n):
    return _induct(S, K, T, r, q, sigma, n, True)[1]


def early_exercise_premium(S, K, T, r, q, sigma, n):
    am, eu = _induct(S, K, T, r, q, sigma, n, True)[0], _induct(S, K, T, r, q, sigma, n, False)[0]
    return None if am is None else am - eu
