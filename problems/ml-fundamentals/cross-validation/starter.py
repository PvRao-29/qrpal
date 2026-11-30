def kfold_indices(n: int, k: int) -> list:
    """k contiguous folds over rows 0..n-1 as [start, end) pairs; the first n % k folds are one row longer."""
    pass


def cv_mse_ridge(X: list, y: list, lam: float, k: int) -> float:
    """Average over the k folds of the held-out MSE of ridge (no intercept) trained on the other folds."""
    pass


def best_lambda(X: list, y: list, lams: list, k: int) -> float:
    """Follow-up: the candidate with the smallest cross-validated MSE (exact ties go to the larger lambda)."""
    pass


def one_se_lambda(X: list, y: list, lams: list, k: int) -> float:
    """Follow-up: the largest candidate whose CV error is within one standard error of the best candidate's."""
    pass
