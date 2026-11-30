"""Scoring a forecast: MSE, MAE, R-squared and out-of-sample R-squared.

With errors e_i = y_i - pred_i:

    MSE = mean(e_i^2)          MAE = mean(|e_i|)
    R^2 = 1 - SSE / SST,       SSE = sum e_i^2,   SST = sum (y_i - ybar)^2.

SST is the SSE of the constant forecast ybar, the best constant in squared error. So R^2 is the fraction of
that baseline error the model removes: 1 for a perfect forecast, 0 for forecasting ybar, negative for anything
worse than ybar. It is not bounded below.

Out of sample the baseline must also be fixed before seeing the test data, so ybar (the mean of the test
outcomes) is replaced by a benchmark number chosen in advance:

    R^2_oos = 1 - SSE / sum (y_i - benchmark)^2.

Because ybar minimises sum (y_i - c)^2 over c, the benchmark's SSE is at least SST, so R^2_oos >= R^2 computed
on the same data.

Time O(n), space O(1).
"""


def _sse(y, pred):
    return sum((a - b) ** 2 for a, b in zip(y, pred))


def mse(y: list, pred: list) -> float:
    return _sse(y, pred) / len(y)


def mae(y: list, pred: list) -> float:
    return sum(abs(a - b) for a, b in zip(y, pred)) / len(y)


def r2_score(y: list, pred: list):
    if all(v == y[0] for v in y):
        return None                                   # constant y: SST = 0
    mean = sum(y) / len(y)
    return 1.0 - _sse(y, pred) / sum((v - mean) ** 2 for v in y)


def oos_r2(y_test: list, pred: list, benchmark: float):
    base = sum((v - benchmark) ** 2 for v in y_test)
    if base == 0:
        return None
    return 1.0 - _sse(y_test, pred) / base
