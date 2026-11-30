"""Monte Carlo Greeks of a European call: pathwise and likelihood-ratio estimators.

S_T = S exp((r - q - sigma^2/2) T + sigma sqrt(T) Z), payoff P = e^{-rT} (S_T - K)^+.
Pathwise (differentiate the payoff along the path; valid because P is Lipschitz in the parameter):
    delta: e^{-rT} 1{S_T > K} dS_T/dS = e^{-rT} 1{S_T > K} S_T / S
    vega:  e^{-rT} 1{S_T > K} dS_T/dsigma = e^{-rT} 1{S_T > K} S_T (sqrt(T) Z - sigma T)
Likelihood ratio (differentiate the density instead, d/dtheta E[P] = E[P d log f / dtheta]); with x - m = sigma sqrt(T) Z:
    delta score: Z / (S sigma sqrt T)
    vega score:  (Z^2 - 1)/sigma - sqrt(T) Z
For a digital, the pathwise derivative is 0 almost surely (wrong: the payoff jumps), while the LR estimator
e^{-rT} 1{S_T > K} Z / (S sigma sqrt T) is unbiased.
Standard error: sample sd with divisor M - 1, over sqrt(M).

Time O(M), space O(M).
"""
import math


def _samples(S, K, T, r, q, sigma, normals, greek, method):
    disc = math.exp(-r * T)
    st, out = math.sqrt(T), []
    for z in normals:
        sT = S * math.exp((r - q - 0.5 * sigma * sigma) * T + sigma * st * z)
        itm = sT > K
        if greek == "delta":
            out.append(disc * sT / S if (method == "pathwise" and itm) else
                       disc * max(sT - K, 0.0) * z / (S * sigma * st) if method == "lr" else 0.0)
        elif greek == "vega":
            out.append(disc * sT * (st * z - sigma * T) if (method == "pathwise" and itm) else
                       disc * max(sT - K, 0.0) * ((z * z - 1) / sigma - st * z) if method == "lr" else 0.0)
        else:                                       # digital delta, likelihood ratio
            out.append(disc * z / (S * sigma * st) if itm else 0.0)
    return out


def mc_delta(S, K, T, r, q, sigma, normals, method):
    xs = _samples(S, K, T, r, q, sigma, normals, "delta", method)
    return sum(xs) / len(xs)


def mc_vega(S, K, T, r, q, sigma, normals, method):
    xs = _samples(S, K, T, r, q, sigma, normals, "vega", method)
    return sum(xs) / len(xs)


def mc_stderr(S, K, T, r, q, sigma, normals, greek, method):
    xs = _samples(S, K, T, r, q, sigma, normals, greek, method)
    m = len(xs)
    mean = sum(xs) / m
    return math.sqrt(sum((x - mean) ** 2 for x in xs) / (m - 1) / m)


def digital_delta(S, K, T, r, q, sigma, normals):
    xs = _samples(S, K, T, r, q, sigma, normals, "digital", "lr")
    return sum(xs) / len(xs)
