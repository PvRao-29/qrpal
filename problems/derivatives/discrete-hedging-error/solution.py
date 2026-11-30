"""Discrete hedging error of a power contract (pays S_T^2) under dS = sigma S dW, r = 0, hedged at N times.

Price V(t, S) = S^2 e^{sigma^2 (T - t)} (E[S_T^2 | S_t = S] with zero rate), delta 2 S e^{sigma^2 (T - t)}.
Hedging error H = V(0, S_0) + sum_i D_i (S_{i+1} - S_i) - S_T^2 = -sum_i e_i with
    e_i = V(t_{i+1}, S_{i+1}) - V(t_i, S_i) - D_i (S_{i+1} - S_i) = S_i^2 e^{sigma^2 tau_{i+1}} (R^2 - 2aR + a),
R = S_{i+1}/S_i, a = e^{sigma^2 dt}, tau_{i+1} = T - t_{i+1}. E[e_i | F_i] = 0 (E R = 1, E R^2 = a), so the e_i are
uncorrelated and Var H = sum_i E[e_i^2], with E[S_i^4] = S_0^4 e^{6 sigma^2 t_i} and
    m = E[(R^2 - 2aR + a)^2] = a^6 - 4a^4 + 4a^3 - a^2 = a^2 x^2 (2 + 4x + x^2),  x = a - 1 = expm1(sigma^2 dt).
The second form avoids the cancellation of four O(1) terms into an O(dt^2) result. The sum over i is geometric:
    Var H = S_0^4 m e^{2 sigma^2 (T - dt)} expm1(4 sigma^2 T) / expm1(4 sigma^2 dt).
For large N, m ~ 2 (sigma^2 dt)^2 and Var H ~ S_0^4 sigma^2 (T/N) e^{2 sigma^2 T} (e^{4 sigma^2 T} - 1) / 2: the sd falls
like 1/sqrt(N). steps_needed: the smallest N with sd(N) <= target, by doubling then bisection (sd is decreasing in N).

Time O(N) for a path, O(1) for the sd, O(log N) for steps_needed.
"""
import math


def hedge_error(path, sigma, T):
    n = len(path) - 1
    dt = T / n
    s2 = sigma * sigma
    h = path[0] ** 2 * math.exp(s2 * T)
    for i in range(n):
        h += 2 * path[i] * math.exp(s2 * (T - i * dt)) * (path[i + 1] - path[i])
    return h - path[-1] ** 2


def hedge_error_sd(S0, sigma, T, N):
    s2 = sigma * sigma
    dt = T / N
    x = math.expm1(s2 * dt)
    a = 1 + x
    m = a * a * x * x * (2 + 4 * x + x * x)
    var = S0 ** 4 * m * math.exp(2 * s2 * (T - dt)) * math.expm1(4 * s2 * T) / math.expm1(4 * s2 * dt)
    return math.sqrt(var)


def steps_needed(S0, sigma, T, target):
    if hedge_error_sd(S0, sigma, T, 1) <= target:
        return 1
    hi = 2
    while hedge_error_sd(S0, sigma, T, hi) > target:
        hi *= 2
    lo = hi // 2                      # sd(lo) > target >= sd(hi)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if hedge_error_sd(S0, sigma, T, mid) > target:
            lo = mid
        else:
            hi = mid
    return hi
