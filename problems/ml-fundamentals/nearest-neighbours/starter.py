def knn_predict(X: list, y: list, x0: list, k: int) -> float:
    """Mean target of the k training rows nearest to x0 (Euclidean distance; ties to the lower row index)."""
    pass


def kernel_predict(X: list, y: list, x0: list, bandwidth: float):
    """Follow-up: Gaussian-kernel weighted mean of y around x0; None if every weight underflows to 0.0."""
    pass
