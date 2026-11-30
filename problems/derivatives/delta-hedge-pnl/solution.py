"""Discrete delta hedging of a short call along a given path, and the gamma-theta decomposition.

Cash account: c_0 = C_0 - D_0 S_0; at t_i (1 <= i <= N-1): c_i = c_{i-1} g - (D_i - D_{i-1}) S_i, g = e^{r dt};
c_N = c_{N-1} g. P&L = c_N + D_{N-1} S_N - (S_N - K)^+.
Over one step the hedged short call changes by -dV + D dS + r(V - D S) dt; with the BS equation
theta + r S D + sigma^2 S^2 Gamma / 2 = r V and dV ~ theta dt + D dS + Gamma dS^2 / 2, this is
Gamma S^2 (sigma^2 dt - (dS/S)^2) / 2: the short-gamma position earns theta and pays for squared moves. Summed and
carried to T it approximates the P&L.

Time O(N), space O(1).
"""
import math


def _N(x):
    return 0.5 * math.erfc(-x / math.sqrt(2))


def _d1(S, K, tau, r, sigma):
    return (math.log(S / K) + (r + 0.5 * sigma * sigma) * tau) / (sigma * math.sqrt(tau))


def _call(S, K, tau, r, sigma):
    d1 = _d1(S, K, tau, r, sigma)
    return S * _N(d1) - K * math.exp(-r * tau) * _N(d1 - sigma * math.sqrt(tau))


def hedge_pnl_two_vols(path, K, T, r, sigma_price, sigma_hedge):
    n = len(path) - 1
    dt = T / n
    g = math.exp(r * dt)
    delta = _N(_d1(path[0], K, T, r, sigma_hedge))
    cash = _call(path[0], K, T, r, sigma_price) - delta * path[0]
    for i in range(1, n):
        new = _N(_d1(path[i], K, T - i * dt, r, sigma_hedge))
        cash = cash * g - (new - delta) * path[i]
        delta = new
    cash *= g
    return cash + delta * path[-1] - max(path[-1] - K, 0.0)


def hedge_pnl(path, K, T, r, sigma):
    return hedge_pnl_two_vols(path, K, T, r, sigma, sigma)


def gamma_theta_estimate(path, K, T, r, sigma):
    n = len(path) - 1
    dt = T / n
    tot = 0.0
    for i in range(n):
        tau = T - i * dt
        d1 = _d1(path[i], K, tau, r, sigma)
        gamma = math.exp(-0.5 * d1 * d1) / math.sqrt(2 * math.pi) / (path[i] * sigma * math.sqrt(tau))
        R = path[i + 1] / path[i] - 1
        tot += 0.5 * gamma * path[i] ** 2 * (sigma * sigma * dt - R * R) * math.exp(r * (T - (i + 1) * dt))
    return tot
