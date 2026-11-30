def mse(y: list, pred: list) -> float:
    """Mean squared error of the forecasts pred for the outcomes y."""
    pass


def mae(y: list, pred: list) -> float:
    """Mean absolute error of the forecasts pred for the outcomes y."""
    pass


def r2_score(y: list, pred: list):
    """1 - SSE / SST, with SST taken about the mean of y; None if every entry of y is the same."""
    pass


def oos_r2(y_test: list, pred: list, benchmark: float):
    """Follow-up: 1 - SSE(pred) / SSE(constant forecast `benchmark`); None if the benchmark's SSE is zero."""
    pass
