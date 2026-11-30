def mean_ci(xs: list, z: float) -> list:
    """[lo, hi] for the mean: sample mean +/- z standard errors (sample sd uses n - 1). None if len(xs) < 2."""
    pass


def flips_needed(p: float, z: float) -> int:
    """Follow-up: fewest flips n so that p is at least z fair-coin standard errors (0.5 / sqrt(n)) from 0.5."""
    pass


def two_sample_t(a: list, b: list) -> float:
    """Follow-up: Welch (unpooled) t-statistic for mean(a) - mean(b). None when it is undefined."""
    pass
