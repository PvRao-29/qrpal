"""Risk contributions of a portfolio (Euler allocation of volatility).

sigma(w) = sqrt(w' S w). The gradient is S w / sigma, so the marginal contribution of asset i is (S w)_i / sigma.
sigma is homogeneous of degree one (sigma(c w) = |c| sigma(w)), so by Euler's theorem sum_i w_i d sigma/d w_i =
sigma: the component contributions w_i (S w)_i / sigma add up to the volatility, and the percent contributions
w_i (S w)_i / (w' S w) add up to 1. Equivalently, the component of asset i is Cov(w_i R_i, R_p) / sigma_p.

Incremental risk: recompute the volatility with w_i set to 0, directly (the shortcut
w'Sw - 2 w_i u_i + w_i^2 S_ii cancels catastrophically when what is left is an almost perfect hedge).

Time O(n^2) for the contributions, O(n^3) for all n incremental risks; space O(n).
"""
import math


def _var_parts(weights, cov):
    n = len(weights)
    u = [sum(cov[i][j] * weights[j] for j in range(n)) for i in range(n)]
    var = sum(weights[i] * u[i] for i in range(n))
    return u, var


def risk_contributions(weights, cov):
    n = len(weights)
    u, var = _var_parts(weights, cov)
    bound = sum(abs(weights[i]) * math.sqrt(max(cov[i][i], 0.0)) for i in range(n)) ** 2
    if var <= 1e-14 * bound:
        return None
    vol = math.sqrt(var)
    marginal = [u[i] / vol for i in range(n)]
    component = [weights[i] * marginal[i] for i in range(n)]
    percent = [weights[i] * u[i] / var for i in range(n)]
    return {"vol": vol, "marginal": marginal, "component": component, "percent": percent}


def incremental_risk(weights, cov):
    n = len(weights)
    vol = math.sqrt(max(_var_parts(weights, cov)[1], 0.0))
    out = []
    for i in range(n):
        w = list(weights)
        w[i] = 0.0
        out.append(vol - math.sqrt(max(_var_parts(w, cov)[1], 0.0)))
    return out
