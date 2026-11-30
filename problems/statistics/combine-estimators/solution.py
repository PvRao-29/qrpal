"""Minimum-variance combination of unbiased estimators.

Two estimators A, B with sds s1, s2 and correlation rho. Any combination w A + (1 - w) B is unbiased, with

    V(w) = w^2 s1^2 + (1 - w)^2 s2^2 + 2 w (1 - w) rho s1 s2.

V is a parabola in w whose leading coefficient is D = s1^2 + s2^2 - 2 rho s1 s2 = Var(A - B). Setting
V'(w) = 0:

    w1 = (s2^2 - rho s1 s2) / D,        V(w1) = s1^2 s2^2 (1 - rho^2) / D.

D = 0 only when rho = 1 and s1 = s2: then A and B are the same random variable up to a constant, every
weight gives the same variance and there is no unique answer (None).

n independent estimators: minimise sum w_i^2 v_i subject to sum w_i = 1. The Lagrange condition
2 w_i v_i = lambda gives w_i proportional to 1 / v_i, and the combined variance is 1 / sum(1 / v_i).

Time O(n), space O(n).
"""


def best_weight(s1, s2, rho):
    c = rho * s1 * s2
    d = s1 * s1 + s2 * s2 - 2.0 * c
    if d <= 0:
        return None
    w = (s2 * s2 - c) / d
    return [w, s1 * s1 * s2 * s2 * (1.0 - rho * rho) / d]


def inverse_variance(variances):
    precision = [1.0 / v for v in variances]
    total = sum(precision)
    return [[p / total for p in precision], 1.0 / total]
