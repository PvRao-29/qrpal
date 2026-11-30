"""The no-trade band for a mean-reverting signal with linear trading costs, by backward induction.

State: the signal state s (a Markov chain with matrix P) and the position x in {-M..M}. Each period, seeing s, move
to x' at cost c |x' - x| and earn x' alpha_s - gamma x'^2; then s moves. With H periods to go:
    W_t(s, x') = x' alpha_s - gamma x'^2 + sum_s' P[s][s'] V_{t+1}(s', x'),     V_H = 0,
    V_t(s, x)  = max_x' W_t(s, x') - c |x' - x|.
W_t(s, .) is concave in x' (a concave reward plus an expectation of the V's, and V stays concave because the
sup-convolution of a concave function with -c|.| is concave). For concave W the local conditions are global:
not trading is optimal at x iff buying one unit gains at most c, W(x+1) - W(x) <= c, and selling one gains at most c,
W(x-1) - W(x) <= c. That set is an interval [lo, hi] (the no-trade band), and from outside it the best move is to the
nearest edge, so V_t(s, x) = W(clip(x, lo, hi)) - c |x - clip(x, lo, hi)|: O(M) per state instead of O(M^2).
Exact ties count as "no trade"; differences are compared with an absolute tolerance of 1e-9.

Time O(H (S^2 M + S M)), space O(S M).
"""
import math

TOL = 1e-9


def _solve(P, alphas, gamma, cost, max_pos, horizon):
    S, M = len(alphas), max_pos
    xs = range(-M, M + 1)
    V = [[0.0] * (2 * M + 1) for _ in range(S)]
    bands = None
    for _ in range(horizon):
        newV, bands = [], []
        for s in range(S):
            W = [x * alphas[s] - gamma * x * x + math.fsum(P[s][r] * V[r][x + M] for r in range(S)) for x in xs]
            ok = [(i == 2 * M or W[i + 1] - W[i] <= cost + TOL) and (i == 0 or W[i - 1] - W[i] <= cost + TOL)
                  for i in range(2 * M + 1)]
            idx = [i for i, v in enumerate(ok) if v]
            lo, hi = idx[0], idx[-1]
            bands.append([lo - M, hi - M])
            newV.append([W[min(max(i, lo), hi)] - cost * abs(i - min(max(i, lo), hi)) for i in range(2 * M + 1)])
        V = newV
    return bands, V


def no_trade_bands(P, alphas, gamma, cost, max_pos, horizon):
    return _solve(P, alphas, gamma, cost, max_pos, horizon)[0]


def optimal_value(P, alphas, gamma, cost, max_pos, horizon, s0, x0):
    return _solve(P, alphas, gamma, cost, max_pos, horizon)[1][s0][x0 + max_pos]
