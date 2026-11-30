"""Independent oracle for error-metrics, in exact fractions (inputs read as the decimals they are written as).
SST by the pairwise identity n * sum_i (y_i - ybar)^2 = sum_{i<j} (y_i - y_j)^2 (no mean); MSE, MAE and the
out-of-sample R^2 straight from their definitions."""
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _sse(y, p):
    return sum((_q(a) - _q(b)) ** 2 for a, b in zip(y, p))


def mse(y, pred):
    return float(_sse(y, pred) / len(y))


def mae(y, pred):
    return float(sum(abs(_q(a) - _q(b)) for a, b in zip(y, pred)) / len(y))


def r2_score(y, pred):
    Y, n = [_q(v) for v in y], len(y)
    sst = sum((Y[i] - Y[j]) ** 2 for i in range(n) for j in range(i + 1, n)) / n
    return None if sst == 0 else float(1 - _sse(y, pred) / sst)


def oos_r2(y_test, pred, benchmark):
    base = sum((_q(v) - _q(benchmark)) ** 2 for v in y_test)
    return None if base == 0 else float(1 - _sse(y_test, pred) / base)


def covers(t):
    return len(t["args"][0]) <= 2000
