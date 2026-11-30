def percentile_interval(xs: list, resamples: list, stat: str, level: float) -> list:
    """[lo, hi]: the percentile bootstrap interval for stat (mean or sd) from the given resample indices."""
    pass


def basic_interval(xs: list, resamples: list, stat: str, level: float) -> list:
    """[lo, hi]: the basic (reverse percentile) bootstrap interval."""
    pass


def bca_interval(xs: list, resamples: list, stat: str, level: float) -> list:
    """Follow-up: [lo, hi], the BCa interval with jackknife acceleration, or None when it is undefined."""
    pass
