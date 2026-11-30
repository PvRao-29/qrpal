def fit_scaler(X_train: list) -> list:
    """[means, sds] of the columns of X_train (sample standard deviation, n - 1)."""
    pass


def transform(X: list, scaler: list) -> list:
    """Z-score every column of X with the stored [means, sds]; a column with sd 0 becomes all zeros."""
    pass


def leak_gap(X_train: list, X_test: list) -> list:
    """Follow-up: per column, the first test row's z-score from train-only statistics minus its z-score from
    statistics pooled over train and test."""
    pass
