"""Diversification: portfolio variance, the equal-correlation case, and the two-asset minimum.

Var(sum w_i R_i) = sum_i sum_j w_i w_j s_i s_j rho_ij.

Equal weights 1/n, common variance v and correlation rho: n diagonal terms v / n^2 and n(n - 1) off-diagonal terms
rho v / n^2, so

    V(n) = v (1 + (n - 1) rho) / n = v (rho + (1 - rho) / n)   ->   rho v   as n -> infinity.

The mean of the average is unchanged, so the Sharpe ratio is multiplied by sqrt(v / V(n)) = sqrt(n / (1 + (n - 1) rho)).

Within a fraction t of the floor: (1 - rho) / n <= t rho, so n = ceil((1 - rho) / (t rho)), at least 1.

Two assets, w on the first: Var = w^2 s1^2 + (1 - w)^2 s2^2 + 2 w (1 - w) rho s1 s2. Setting the derivative to zero,

    w = (s2^2 - rho s1 s2) / (s1^2 + s2^2 - 2 rho s1 s2),

and the denominator is Var(R1 - R2), zero only when s1 = s2 and rho = 1.

Time O(m^2) for portfolio_vol, O(1) for the rest.
"""
import math


def portfolio_vol(weights, vols, corr):
    x = [w * s for w, s in zip(weights, vols)]
    m = len(x)
    var = math.fsum(x[i] * x[j] * corr[i][j] for i in range(m) for j in range(m))
    return math.sqrt(max(var, 0.0))


def equal_weight_variance(var, rho, n):
    return var * (1.0 + (n - 1) * rho) / n


def combined_sharpe(sharpe, rho, n):
    return sharpe * math.sqrt(n / (1.0 + (n - 1) * rho))


def strategies_needed(rho, target):
    if rho == 0:
        return None
    return max(1, math.ceil((1.0 - rho) / (target * rho)))


def min_var_weight(s1, s2, rho):
    if s1 == s2 and rho == 1:
        return None
    return (s2 * s2 - rho * s1 * s2) / (s1 * s1 + s2 * s2 - 2.0 * rho * s1 * s2)
