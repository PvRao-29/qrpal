"""Stambaugh bias: a persistent predictor whose shocks are correlated with returns.

Model. r_t = alpha + beta x_{t-1} + u_t and x_t = theta + rho x_{t-1} + v_t (t = 1..T). Project u on v:
u_t = gamma v_t + e_t with gamma = sigma_uv / sigma_v^2 and e independent of the whole v path (exactly so for
normal shocks, and in the discrete model of Part 2 by construction). Substitute v_t = x_t - theta - rho x_{t-1}:
    r_t = (alpha - gamma theta) + (beta - gamma rho) x_{t-1} + gamma x_t + e_t.
The OLS slope of r_t on [1, x_{t-1}] is linear in r; the regressor x_t, regressed on [1, x_{t-1}], has slope rhohat.
So bhat = (beta - gamma rho) + gamma rhohat + (a term linear in e, mean zero given x), hence exactly
    E[bhat - beta] = gamma E[rhohat - rho].
With Kendall's E[rhohat - rho] ~ -(1 + 3 rho)/T: first-order bias -gamma (1 + 3 rho)/T.

Part 2 enumerates the 2^T equally likely shock paths (x_0 = 0, v = +-1) and averages rhohat; the sign flip
v -> -v maps x -> -x and leaves rhohat unchanged, so half the paths suffice. O(2^T T).

Follow-up on data: gammahat = slope of the residuals u_hat on v_hat (by Frisch-Waugh-Lovell it is the coefficient
of x_t when r_t is regressed on [1, x_{t-1}, x_t]); corrected slope bhat + gammahat (1 + 3 rhohat)/T. O(T).
"""
import math


def stambaugh_bias(rho, sigma_uv, sigma_v, T):
    return -(sigma_uv / (sigma_v * sigma_v)) * (1 + 3 * rho) / T


def _slope(z, w):
    n = len(z)
    mz, mw = math.fsum(z) / n, math.fsum(w) / n
    szz = math.fsum((a - mz) ** 2 for a in z)
    return math.fsum((a - mz) * (b - mw) for a, b in zip(z, w)) / szz


def exact_slope_bias(rho, gamma, T):
    total = 0.0
    count = 0
    for mask in range(1 << (T - 1)):           # v_1 = +1; the mirror paths give the same rhohat
        x = [0.0]
        for t in range(T):
            v = 1.0 if t == 0 or (mask >> (t - 1)) & 1 else -1.0
            x.append(rho * x[-1] + v)
        total += _slope(x[:-1], x[1:])
        count += 1
    return gamma * (total / count - rho)


def predictive_regression(r, x):
    T = len(r)
    if T < 3 or len(x) != T + 1:
        return None
    z, w = x[:-1], x[1:]
    mz = math.fsum(z) / T
    dz = [a - mz for a in z]
    szz = math.fsum(a * a for a in dz)
    if szz == 0 or max(z) == min(z):
        return None
    mw, mr = math.fsum(w) / T, math.fsum(r) / T
    rho = math.fsum(a * (b - mw) for a, b in zip(dz, w)) / szz
    beta = math.fsum(a * (b - mr) for a, b in zip(dz, r)) / szz
    vhat = [b - mw - rho * a for a, b in zip(dz, w)]
    uhat = [b - mr - beta * a for a, b in zip(dz, r)]
    svv = math.fsum(a * a for a in vhat)
    if svv == 0:
        return None
    gamma = math.fsum(a * b for a, b in zip(uhat, vhat)) / svv
    return [beta, rho, gamma, beta + gamma * (1 + 3 * rho) / T]
