"""Standardising features without leaking the test set.

fit_scaler learns one mean and one sample standard deviation per column from the training rows:

    mean_j = (1/n) sum_i x_ij,        sd_j = sqrt( sum_i (x_ij - mean_j)^2 / (n - 1) ).

transform applies those stored numbers to any rows, z = (x - mean_j) / sd_j. Nothing is re-estimated from the
rows being transformed: that is the whole point. A column with sd 0 is constant in training and is mapped to 0.

leak_gap standardises the first test row twice, once with the training statistics and once with statistics
fitted on train and test stacked together, and returns the difference. The pooled version lets the test row
move the mean towards itself and inflate the sd, so an unusual test value is pulled towards zero. (With N
pooled rows no z-score can exceed (N - 1) / sqrt(N) in size, however extreme the value.)

Time O(n p), space O(n p) for the transformed copy.
"""
import math


def fit_scaler(X_train: list) -> list:
    n, p = len(X_train), len(X_train[0])
    means, sds = [], []
    for j in range(p):
        col = [row[j] for row in X_train]
        m = sum(col) / n
        means.append(m)
        sds.append(math.sqrt(sum((v - m) ** 2 for v in col) / (n - 1)))
    return [means, sds]


def _z(x, mean, sd):
    return (x - mean) / sd if sd > 0 else 0.0


def transform(X: list, scaler: list) -> list:
    means, sds = scaler
    return [[_z(v, m, s) for v, m, s in zip(row, means, sds)] for row in X]


def leak_gap(X_train: list, X_test: list) -> list:
    row = X_test[0]
    clean = transform([row], fit_scaler(X_train))[0]
    leaky = transform([row], fit_scaler(list(X_train) + list(X_test)))[0]
    return [a - b for a, b in zip(clean, leaky)]
