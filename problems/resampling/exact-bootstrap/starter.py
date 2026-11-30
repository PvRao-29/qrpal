def distinct_resamples(n: int) -> int:
    """Number of distinct bootstrap resamples (multisets of draw counts) of n observations."""
    pass


def exact_bootstrap(xs: list, stat: str) -> list:
    """[bias, se] of the exact bootstrap distribution of stat (mean, median, midrange, plugin_sd) over all n^n
    resamples."""
    pass


def bootstrap_median(xs: list) -> list:
    """Follow-up: [bias, se] of the exact bootstrap distribution of the median for odd n, or None for even n."""
    pass
