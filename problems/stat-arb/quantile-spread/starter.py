def quantile_buckets(signal: list, q: int) -> list:
    """Bucket 0..q-1 of each present value by its average rank; None for missing values."""
    pass


def quantile_spread(signals: list, returns: list, q: int) -> list:
    """Per period: mean return of the top bucket minus the bottom bucket; None if either is empty."""
    pass


def spread_summary(signals: list, returns: list, q: int) -> list:
    """Follow-up: [mean spread, t-statistic] over the periods with a spread; None if undefined."""
    pass
