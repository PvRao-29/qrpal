def n_splits(groups: int, k: int) -> int:
    """Number of ways to hold out k of the groups."""
    pass


def n_paths(groups: int, k: int) -> int:
    """Number of complete backtest paths the splits can be assembled into."""
    pass


def cpcv_splits(n: int, groups: int, k: int) -> list:
    """One [test_ranges, train_ranges] per combination, in lexicographic order; merged half-open ranges."""
    pass


def cpcv_purged(n: int, groups: int, k: int, horizon: int) -> list:
    """Follow-up: the same splits with training observations within `horizon` of any test observation removed."""
    pass
