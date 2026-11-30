"""Moving a distribution.

One step. To be in t after the step the chain was in some s and moved s -> t, so
new[t] = sum_s dist[s] P[s][t]: the row vector dist times P.

n steps. P(X_n = j | X_0 = i) is entry j of e_i P^n. Push the unit vector e_i forward n times: O(n m^2), with no
need to form the matrix P^n (O(n m^3) by repeated multiplication).

Two states. With x_n = P(X_n = 0): x_{n+1} = (1 - a) x_n + b (1 - x_n) = b + (1 - a - b) x_n. The fixed point is
pi_0 = b / (a + b), and x_{n+1} - pi_0 = (1 - a - b)(x_n - pi_0). So with lam = 1 - a - b and s = a + b > 0,

    P^n = (1 / s) [[b, a], [b, a]]  +  (lam^n / s) [[a, -a], [-b, b]],

which is P^n[0][1] = a (1 - lam^n) / s and P^n[1][0] = b (1 - lam^n) / s. s = 0 means P = I. For s = 2 (lam = -1)
the formula still holds and alternates. lam^n is computed as exp(n log|lam|) through log1p, and 1 - lam^n through
expm1, so that a tiny s and a huge n keep their digits.

Time O(n m^2) for n_step, O(1) for the two-state closed form.
"""
import math


def step(P, dist):
    m = len(P)
    out = [0.0] * m
    for s in range(m):
        w = dist[s]
        if w:
            row = P[s]
            for t in range(m):
                out[t] += w * row[t]
    return out


def n_step(P, i, j, n):
    dist = [0.0] * len(P)
    dist[i] = 1.0
    for _ in range(n):
        dist = step(P, dist)
    return dist[j]


def two_state_n_step(a, b, n):
    s = a + b
    if n == 0 or s == 0.0:
        return [[1.0, 0.0], [0.0, 1.0]]
    if s <= 1.0:                                   # lam = 1 - s in [0, 1)
        if s == 1.0:
            decay = 1.0                            # lam = 0: lam^n = 0 for n >= 1
        else:
            L = n * math.log1p(-s)                 # log(lam^n)
            decay = -math.expm1(L)                 # 1 - lam^n, accurate when lam^n is close to 1
    else:                                          # lam = 1 - s in [-1, 0): |lam| = 1 - d with d = (1 - a) + (1 - b)
        d = (1.0 - a) + (1.0 - b)
        L = n * math.log1p(-d) if d > 0.0 else 0.0
        if n % 2 == 0:
            decay = -math.expm1(L)                 # lam^n > 0
        else:
            decay = 1.0 + math.exp(L)              # lam^n < 0
    p01 = a * decay / s
    p10 = b * decay / s
    return [[1.0 - p01, p01], [p10, 1.0 - p10]]
