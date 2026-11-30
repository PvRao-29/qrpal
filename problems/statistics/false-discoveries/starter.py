def bonferroni(pvalues: list, alpha: float) -> list:
    """Sorted indices rejected by the Bonferroni rule at family-wise level alpha."""
    pass


def benjamini_hochberg(pvalues: list, q: float) -> list:
    """Sorted indices rejected by the Benjamini-Hochberg step-up procedure at false-discovery rate q."""
    pass


def bh_adjusted(pvalues: list) -> list:
    """Follow-up: for each hypothesis, in input order, the smallest q at which benjamini_hochberg rejects it."""
    pass
