def walk_forward(n: int, train: int, test: int, anchored: bool) -> list:
    """Walk-forward splits as [train_start, train_end, test_start, test_end] (half-open), in time order."""
    pass


def purged_kfold(n: int, k: int, horizon: int, embargo: int) -> list:
    """Follow-up: for each of k contiguous folds, [test_start, test_end, train_indices] after purging and embargo."""
    pass
