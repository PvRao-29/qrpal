"""Bias, variance and MSE of SS / d, where SS = sum (x_i - xbar)^2.

For any iid sample with variance sigma2 and fourth central moment mu4 = kurtosis * sigma2^2:
    E[SS] = (n - 1) sigma2,
    Var(s^2) = (mu4 - sigma2^2 (n - 3) / (n - 1)) / n   for s^2 = SS / (n - 1),
so Var(SS) = (n - 1) sigma2^2 ((n - 1) kurtosis - (n - 3)) / n. For normal data (kurtosis 3) this is
2 (n - 1) sigma2^2. Then for the estimator SS / d:
    bias = sigma2 (n - 1 - d) / d,   variance = Var(SS) / d^2,   mse = bias^2 + variance.
The bias is written with n - 1 - d in the numerator: (n - 1) / d - 1 cancels catastrophically when n is huge.

MSE(d) = E[SS^2] / d^2 - 2 sigma2 E[SS] / d + sigma2^2 is a quadratic in 1 / d, minimised at
    d* = E[SS^2] / (sigma2 E[SS]) = (n - 1) (1 + Var(SS) / E[SS]^2) = (n - 1) + ((n - 1) kurtosis - (n - 3)) / n,
which is n + 1 for normal data. With n = 1, SS = 0 and every d has the same MSE: None.

Time and space O(1).
"""


def _var_ss(n, sigma2, kurtosis):
    return (n - 1) * sigma2 * sigma2 * ((n - 1) * kurtosis - (n - 3)) / n


def _risk(n, d, sigma2, var_ss):
    bias = sigma2 * (n - 1 - d) / d
    var = var_ss / (d * d)
    return [bias, var, bias * bias + var]


def divisor_risk(n, d, sigma2):
    return _risk(n, d, sigma2, 2 * (n - 1) * sigma2 * sigma2)


def divisor_risk_general(n, d, sigma2, kurtosis):
    return _risk(n, d, sigma2, _var_ss(n, sigma2, kurtosis))


def best_divisor(n, kurtosis):
    if n < 2:
        return None
    return (n - 1) + ((n - 1) * kurtosis - (n - 3)) / n
